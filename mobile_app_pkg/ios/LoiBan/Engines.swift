// The four on-device engines, with the same settings as deploy/modal/server.py and the Android app.
// Model layout under <bundle>/models mirrors android/app/src/main/assets:
//   llm/hmong-hy-mt3-*.gguf, zipformer/, zipformer_vi/, vits/
import Foundation
import SherpaOnnxC

final class Engines {
    static let shared = Engines()

    private(set) var asrHmong: OnlineAsr?
    private(set) var asrVi: OnlineAsr?
    private(set) var tts: SherpaOnnxOfflineTtsWrapper?
    private(set) var llm: LlamaEngine?
    private(set) var errors: [String: String] = [:]
    private(set) var loaded = false
    let locks = ["asr_hmong": NSLock(), "asr_vi": NSLock(), "tts": NSLock(), "llm": NSLock()]
    private let loadedSignal = DispatchSemaphore(value: 0)

    let dir: URL = Bundle.main.resourceURL!.appendingPathComponent("models")
    private let threads = max(2, min(4, ProcessInfo.processInfo.activeProcessorCount - 2))

    func loadInBackground() {
        Thread.detachNewThread { [self] in
            for (name, load) in [("asr_hmong", loadAsrHmong), ("asr_vi", loadAsrVi), ("tts", loadTts), ("llm", loadLlm)] as [(String, () throws -> Void)] {
                do { try load(); NSLog("[✓] %@ loaded", name) } catch { errors[name] = "\(error)"; NSLog("[!] %@ failed: %@", name, "\(error)") }
            }
            loaded = true
            loadedSignal.signal()
        }
    }

    /// A request that arrives during start-up waits for the models, as on the server.
    func waitLoaded() {
        if loaded { return }
        _ = loadedSignal.wait(timeout: .now() + 120)
        loadedSignal.signal()
    }

    private func need(_ rel: String) throws -> String {
        let p = dir.appendingPathComponent(rel).path
        guard FileManager.default.fileExists(atPath: p) else { throw EngineError.load("missing models/\(rel)") }
        return p
    }

    private func loadAsrHmong() throws {
        // Beam search, 4 paths, blank penalty 0.40, 0 hotwords (ZipformerEngineManager.java).
        // The RNN-LM is not used: sherpa-onnx's C API has no LM option for streaming recognisers.
        let model = sherpaOnnxOnlineModelConfig(
            tokens: try need("zipformer/tokens.txt"),
            transducer: sherpaOnnxOnlineTransducerModelConfig(
                encoder: try need("zipformer/encoder.int8.onnx"),
                decoder: try need("zipformer/decoder.int8.onnx"),
                joiner: try need("zipformer/joiner.int8.onnx")),
            numThreads: threads)
        var cfg = sherpaOnnxOnlineRecognizerConfig(
            featConfig: sherpaOnnxFeatureConfig(), modelConfig: model,
            decodingMethod: "modified_beam_search", maxActivePaths: 4, blankPenalty: 0.40)
        asrHmong = try OnlineAsr(config: &cfg)
    }

    private func loadAsrVi() throws {
        // Streaming Vietnamese zipformer, greedy, as server.py and the APK (encoder.onnx/joiner.onnx).
        let model = sherpaOnnxOnlineModelConfig(
            tokens: try need("zipformer_vi/tokens.txt"),
            transducer: sherpaOnnxOnlineTransducerModelConfig(
                encoder: try need("zipformer_vi/encoder.onnx"),
                decoder: try need("zipformer_vi/decoder.onnx"),
                joiner: try need("zipformer_vi/joiner.onnx")),
            numThreads: threads)
        var cfg = sherpaOnnxOnlineRecognizerConfig(
            featConfig: sherpaOnnxFeatureConfig(), modelConfig: model, decodingMethod: "greedy_search")
        asrVi = try OnlineAsr(config: &cfg)
    }

    private func loadTts() throws {
        let vits = sherpaOnnxOfflineTtsVitsModelConfig(
            model: try need("vits/model.onnx"), tokens: try need("vits/tokens.txt"),
            noiseScale: 0.45, noiseScaleW: 0.55, lengthScale: 0.98)  // same as VitsPiperEngineManager.java
        var cfg = sherpaOnnxOfflineTtsConfig(model: sherpaOnnxOfflineTtsModelConfig(vits: vits, numThreads: threads))
        let t = SherpaOnnxOfflineTtsWrapper(config: &cfg)
        tts = t
    }

    private func loadLlm() throws {
        let llmDir = dir.appendingPathComponent("llm")
        let found = (try? FileManager.default.contentsOfDirectory(atPath: llmDir.path))?
            .filter { $0.hasPrefix("hmong-hy-mt3-") && $0.hasSuffix(".gguf") }.sorted() ?? []
        guard let name = found.last else { throw EngineError.load("missing models/llm/hmong-hy-mt3-*.gguf") }
        NSLog("LLM: %@", name)
        llm = try LlamaEngine(path: llmDir.appendingPathComponent(name).path)
    }

    func status() -> [String: String] {
        let ready: [String: Bool] = ["asr_hmong": asrHmong != nil, "asr_vi": asrVi != nil, "tts": tts != nil, "llm": llm != nil]
        return ready.mapValues { _ in "" }.reduce(into: [:]) { out, kv in
            out[kv.key] = ready[kv.key]! ? "ready" : (errors[kv.key] ?? (loaded ? "unavailable" : "loading"))
        }
    }

    // MARK: - Requests

    func transcribe(samples input: [Float], sr: Int, lang: String) -> String {
        waitLoaded()
        var text = ""
        if lang == "hmong" {
            guard let rec = asrHmong else { return "" }
            locks["asr_hmong"]!.lock(); defer { locks["asr_hmong"]!.unlock() }
            func decode(_ x: [Float]) -> String { rec.decode(x, sr: sr) }
            let trimmed = MvnText.trimForMong(input, sr: sr)
            text = decode(trimmed)
            if text.isEmpty {  // quiet speaker: retry louder, as QuietSpeechGain.forRetry
                let boosted = MvnText.quietGainForRetry(trimmed, sr: sr)
                if boosted != trimmed { text = decode(boosted) }
            }
        } else {
            guard let rec = asrVi else { return "" }
            locks["asr_vi"]!.lock(); defer { locks["asr_vi"]!.unlock() }
            text = rec.decode(input, sr: sr, lead: max(1600, sr / 5))  // leading silence, as server.py
            // As ZipformerViEngineManager: a result that is only punctuation or symbols counts as silence.
            if text.unicodeScalars.allSatisfy({ !CharacterSet.alphanumerics.contains($0) }) { text = "" }
        }
        return text
    }

    func speak(_ raw: String, rate: Double) -> (samples: [Float], sampleRate: Int)? {
        waitLoaded()
        guard let tts else { return nil }
        let nfd = MvnText.prepareTextForPiper(String(raw.prefix(500)))
        if nfd.isEmpty { return nil }
        var speed = min(max(rate, 0.5), 1.5)
        let words = nfd.split(separator: " ").count
        if words > 0 && words <= 3 { speed = max(0.75, speed * 0.84) }  // short phrases a little slower, as speakPhonetic
        locks["tts"]!.lock(); defer { locks["tts"]!.unlock() }
        let audio = tts.generate(text: nfd, sid: 0, speed: Float(speed))
        return (audio.samples, Int(audio.sampleRate))
    }
}

/// Streaming zipformer used on whole clips: a fresh stream per request, as server.py does.
final class OnlineAsr {
    private let rec: OpaquePointer
    init(config: UnsafePointer<SherpaOnnxOnlineRecognizerConfig>) throws {
        guard let r = SherpaOnnxCreateOnlineRecognizer(config) else { throw EngineError.load("cannot create streaming recogniser") }
        rec = r
    }
    deinit { SherpaOnnxDestroyOnlineRecognizer(rec) }

    func decode(_ x: [Float], sr: Int, lead: Int = 0) -> String {
        guard let s = SherpaOnnxCreateOnlineStream(rec) else { return "" }
        defer { SherpaOnnxDestroyOnlineStream(s) }
        if lead > 0 { SherpaOnnxOnlineStreamAcceptWaveform(s, Int32(sr), [Float](repeating: 0, count: lead), Int32(lead)) }
        SherpaOnnxOnlineStreamAcceptWaveform(s, Int32(sr), x, Int32(x.count))
        let tail = [Float](repeating: 0, count: max(1600, sr / 2))  // trailing frames, as the APK
        SherpaOnnxOnlineStreamAcceptWaveform(s, Int32(sr), tail, Int32(tail.count))
        SherpaOnnxOnlineStreamInputFinished(s)
        while SherpaOnnxIsOnlineStreamReady(rec, s) != 0 { SherpaOnnxDecodeOnlineStream(rec, s) }
        guard let r = SherpaOnnxGetOnlineStreamResult(rec, s) else { return "" }
        defer { SherpaOnnxDestroyOnlineRecognizerResult(r) }
        return (r.pointee.text.map { String(cString: $0) } ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
    }
}
