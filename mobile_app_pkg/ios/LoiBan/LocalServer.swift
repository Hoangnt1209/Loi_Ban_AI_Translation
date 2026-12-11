// A small HTTP server on 127.0.0.1 that serves the shared web UI (www/) and the same four
// endpoints as deploy/modal/server.py, answered by the on-device engines. The web UI's
// web_bridge.js already talks to these endpoints on its own origin, so it runs unchanged.
import Foundation
import Network

final class LocalServer {
    static let port: UInt16 = 47815  // fixed: the web UI keeps its saved data per origin
    private var listener: NWListener?
    private let queue = DispatchQueue(label: "loiban.http", attributes: .concurrent)
    private let www = Bundle.main.resourceURL!.appendingPathComponent("www")
    private var ttsCache: [String: Data] = [:]
    private var ttsOrder: [String] = []
    private let cacheLock = NSLock()
    private let synthLock = NSLock()

    func start() throws {
        let params = NWParameters.tcp
        params.requiredLocalEndpoint = NWEndpoint.hostPort(host: "127.0.0.1", port: NWEndpoint.Port(rawValue: Self.port)!)
        params.allowLocalEndpointReuse = true
        let l = try NWListener(using: params)
        l.newConnectionHandler = { [weak self] c in
            c.start(queue: self!.queue)
            self?.receive(c, buffer: Data())
        }
        l.start(queue: queue)
        listener = l
    }

    // MARK: - HTTP parsing

    private struct Request { var method: String; var path: String; var query: [String: String]; var headers: [String: String]; var body: Data }

    private func receive(_ c: NWConnection, buffer: Data) {
        c.receive(minimumIncompleteLength: 1, maximumLength: 1 << 20) { [self] data, _, done, err in
            var buf = buffer
            if let data { buf.append(data) }
            if let req = parse(buf) {
                queue.async { self.handle(req, c) }
            } else if done || err != nil {
                c.cancel()
            } else {
                receive(c, buffer: buf)
            }
        }
    }

    private func parse(_ buf: Data) -> Request? {
        guard let end = buf.range(of: Data("\r\n\r\n".utf8)) else { return nil }
        let head = String(decoding: buf[..<end.lowerBound], as: UTF8.self).components(separatedBy: "\r\n")
        let parts = head[0].split(separator: " ")
        guard parts.count >= 2 else { return nil }
        var headers: [String: String] = [:]
        for line in head.dropFirst() {
            if let i = line.firstIndex(of: ":") { headers[line[..<i].lowercased()] = line[line.index(after: i)...].trimmingCharacters(in: .whitespaces) }
        }
        let length = Int(headers["content-length"] ?? "0") ?? 0
        let body = buf[end.upperBound...]
        if body.count < length { return nil }
        let comps = URLComponents(string: String(parts[1]))
        var query: [String: String] = [:]
        comps?.queryItems?.forEach { query[$0.name] = $0.value ?? "" }
        return Request(method: String(parts[0]), path: comps?.path ?? "/", query: query, headers: headers, body: Data(body.prefix(length)))
    }

    // MARK: - Responses

    private func send(_ c: NWConnection, status: Int = 200, type: String, body: Data, extra: [String: String] = [:], range: String? = nil) {
        var status = status, body = body, extra = extra
        extra["Accept-Ranges"] = "bytes"
        if let range, status == 200, let r = Self.byteRange(range, size: body.count) {  // <audio> in WebKit asks for ranges
            extra["Content-Range"] = "bytes \(r.lowerBound)-\(r.upperBound - 1)/\(body.count)"
            body = body.subdata(in: r); status = 206
        }
        var head = "HTTP/1.1 \(status) \(status == 206 ? "Partial Content" : status < 400 ? "OK" : "Error")\r\nContent-Type: \(type)\r\nContent-Length: \(body.count)\r\nConnection: close\r\n"
        for (k, v) in extra { head += "\(k): \(v)\r\n" }
        var out = Data((head + "\r\n").utf8); out.append(body)
        c.send(content: out, completion: .contentProcessed { _ in c.cancel() })
    }

    private static func byteRange(_ h: String, size: Int) -> Range<Int>? {
        guard h.hasPrefix("bytes="), size > 0 else { return nil }
        let p = h.dropFirst(6).split(separator: "-", omittingEmptySubsequences: false)
        guard p.count == 2 else { return nil }
        if p[0].isEmpty, let n = Int(p[1]) { return max(0, size - n)..<size }
        guard let a = Int(p[0]), a < size else { return nil }
        let b = Int(p[1]).map { min($0, size - 1) } ?? size - 1
        return a <= b ? a..<(b + 1) : nil
    }

    private func json(_ c: NWConnection, _ obj: Any, status: Int = 200) {
        send(c, status: status, type: "application/json", body: (try? JSONSerialization.data(withJSONObject: obj)) ?? Data("{}".utf8))
    }

    private func handle(_ r: Request, _ c: NWConnection) {
        switch (r.method, r.path) {
        case ("GET", "/api/health"): health(c)
        case ("POST", "/api/transcribe_b64"): transcribe(r, c)
        case ("GET", "/api/tts_stream"): tts(r, c)
        case ("POST", "/api/asr_stream"): asrStream(r, c)
        case ("POST", "/v1/chat/completions"): chat(r, c)
        case ("GET", _), ("HEAD", _): file(r, c)
        default: json(c, ["detail": "not found"], status: 404)
        }
    }

    private func health(_ c: NWConnection) {
        let st = Engines.shared.status()
        json(c, ["ok": st.values.allSatisfy { $0 == "ready" }, "loading": !Engines.shared.loaded, "engines": st])
    }

    private func transcribe(_ r: Request, _ c: NWConnection) {
        guard let o = try? JSONSerialization.jsonObject(with: r.body) as? [String: Any], let b64 = o["base64"] as? String,
              let wav = Data(base64Encoded: b64, options: .ignoreUnknownCharacters), let (samples, sr) = Wav.read(wav) else {
            return json(c, ["detail": "invalid WAV"], status: 400)
        }
        if samples.count / max(sr, 1) > 30 { return json(c, ["detail": "audio longer than 30s"], status: 400) }
        json(c, ["text": Engines.shared.transcribe(samples: samples, sr: sr, lang: (o["lang"] as? String) ?? "vi")])
    }

    // Live recognition: op=start (lang), op=feed (raw little-endian Float32 PCM at sr), op=finish, op=cancel.
    private var asrSessions: [String: AsrSession] = [:]
    private let asrLock = NSLock()

    private func asrStream(_ r: Request, _ c: NWConnection) {
        let id = r.query["id"] ?? ""
        asrLock.lock(); let session = asrSessions[id]; asrLock.unlock()
        switch r.query["op"] ?? "" {
        case "start":
            guard let s = Engines.shared.startAsr(lang: r.query["lang"] ?? "vi") else { return json(c, ["detail": "asr not ready"], status: 503) }
            asrLock.lock(); asrSessions[id] = s; asrLock.unlock()
            json(c, ["ok": true])
        case "feed":
            guard let session, let sr = Int(r.query["sr"] ?? ""), sr > 0 else { return json(c, ["detail": "no session"], status: 404) }
            var samples = [Float](repeating: 0, count: r.body.count / 4)  // copy: the body may be unaligned
            _ = samples.withUnsafeMutableBytes { r.body.copyBytes(to: $0) }
            json(c, ["text": Engines.shared.feedAsr(session, samples: samples, sr: sr)])
        case "finish":
            asrLock.lock(); asrSessions.removeValue(forKey: id); asrLock.unlock()
            guard let session else { return json(c, ["detail": "no session"], status: 404) }
            json(c, ["text": Engines.shared.finishAsr(session)])
        default:
            asrLock.lock(); asrSessions.removeValue(forKey: id); asrLock.unlock()
            json(c, ["ok": true])
        }
    }

    private func tts(_ r: Request, _ c: NWConnection) {
        let text = (r.query["text"] ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        if text.isEmpty { return json(c, ["detail": "empty text"], status: 400) }
        let rate = Double(r.query["rate"] ?? "1") ?? 1
        let key = "\(rate)|\(text)"
        // One synthesis at a time (the engine is single-threaded anyway), checking the cache inside the
        // lock: a piece the UI prefetched while the previous one played is then served, not made twice.
        synthLock.lock()
        cacheLock.lock(); var wav = ttsCache[key]; cacheLock.unlock()
        if wav == nil, let a = Engines.shared.speak(text, rate: rate) {
            wav = Wav.write(a.samples, sampleRate: a.sampleRate)
            cacheLock.lock()
            ttsCache[key] = wav; ttsOrder.append(key)
            if ttsOrder.count > 30 { ttsCache.removeValue(forKey: ttsOrder.removeFirst()) }
            cacheLock.unlock()
        }
        synthLock.unlock()
        if wav == nil { return json(c, ["detail": "tts unavailable"], status: 503) }
        send(c, type: "audio/wav", body: wav!, extra: ["Cache-Control": "no-store"], range: r.headers["range"])
    }

    private func chat(_ r: Request, _ c: NWConnection) {
        guard let o = try? JSONSerialization.jsonObject(with: r.body) as? [String: Any],
              let msgs = o["messages"] as? [[String: Any]], !msgs.isEmpty else { return json(c, ["detail": "messages missing"], status: 400) }
        let messages = msgs.map { (role: ($0["role"] as? String) ?? "user", content: ($0["content"] as? String) ?? "") }
        if messages.reduce(0, { $0 + $1.content.count }) > 4000 { return json(c, ["detail": "messages too long"], status: 400) }
        let maxTokens = min((o["max_tokens"] as? Int) ?? 64, 256)
        let temp = Float((o["temperature"] as? Double) ?? 0)
        let penalty = Float((o["repeat_penalty"] as? Double) ?? 1.1)
        let id = "chatcmpl-" + UUID().uuidString.prefix(8)

        if (o["stream"] as? Bool) == true {
            // Same SSE shape as llama-server; headers go out at once, tokens follow as they are made.
            let head = "HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nCache-Control: no-cache\r\nConnection: close\r\n\r\n"
            c.send(content: Data(head.utf8), completion: .contentProcessed { _ in })
            let event = { (delta: [String: Any], finish: String?) -> Data in
                let chunk: [String: Any] = ["id": id, "object": "chat.completion.chunk", "model": "loiban",
                                            "choices": [["index": 0, "delta": delta, "finish_reason": finish.map { $0 as Any } ?? NSNull()]]]
                let j = (try? JSONSerialization.data(withJSONObject: chunk)) ?? Data()
                return Data("data: ".utf8) + j + Data("\n\n".utf8)
            }
            Engines.shared.waitLoaded()
            guard let llm = Engines.shared.llm else {
                c.send(content: Data("data: [DONE]\n\n".utf8), completion: .contentProcessed { _ in c.cancel() }); return
            }
            let lock = Engines.shared.locks["llm"]!
            lock.lock()
            c.send(content: event(["role": "assistant"], nil), completion: .contentProcessed { _ in })
            var open = true
            llm.generate(messages: messages, maxTokens: maxTokens, temperature: temp, repeatPenalty: penalty) { piece in
                if c.state != .ready { open = false; return false }  // the app aborted the request
                c.send(content: event(["content": piece], nil), completion: .contentProcessed { _ in })
                return open
            }
            lock.unlock()
            c.send(content: event([:], "stop") + Data("data: [DONE]\n\n".utf8), completion: .contentProcessed { _ in c.cancel() })
            return
        }

        Engines.shared.waitLoaded()
        guard let llm = Engines.shared.llm else { return json(c, ["detail": "llm unavailable"], status: 503) }
        let lock = Engines.shared.locks["llm"]!
        lock.lock()
        let text = llm.generate(messages: messages, maxTokens: maxTokens, temperature: temp, repeatPenalty: penalty)
        lock.unlock()
        json(c, ["id": id, "object": "chat.completion", "model": "loiban",
                 "choices": [["index": 0, "message": ["role": "assistant", "content": text], "finish_reason": "stop"]]])
    }

    private static let types = ["html": "text/html; charset=utf-8", "js": "application/javascript; charset=utf-8", "css": "text/css; charset=utf-8",
                                "json": "application/json", "webmanifest": "application/manifest+json", "png": "image/png", "jpg": "image/jpeg",
                                "jpeg": "image/jpeg", "svg": "image/svg+xml", "ico": "image/x-icon", "wav": "audio/wav", "mp3": "audio/mpeg",
                                "m4a": "audio/mp4", "ogg": "audio/ogg", "csv": "text/csv; charset=utf-8", "woff2": "font/woff2", "txt": "text/plain; charset=utf-8"]

    private func file(_ r: Request, _ c: NWConnection) {
        var rel = r.path.removingPercentEncoding ?? r.path
        if rel.hasSuffix("/") { rel += "index.html" }
        let url = www.appendingPathComponent(rel).standardizedFileURL
        guard url.path.hasPrefix(www.standardizedFileURL.path), let data = try? Data(contentsOf: url) else {
            return json(c, ["detail": "not found"], status: 404)
        }
        send(c, type: Self.types[url.pathExtension.lowercased()] ?? "application/octet-stream", body: r.method == "HEAD" ? Data() : data,
             extra: ["Cache-Control": "no-cache"], range: r.headers["range"])
    }
}

enum Wav {
    /// 16-bit PCM WAV -> mono float samples and sample rate.
    static func read(_ d: Data) -> ([Float], Int)? {
        guard d.count > 44, d.prefix(4) == Data("RIFF".utf8) else { return nil }
        let u16 = { (o: Int) -> Int in Int(d[o]) | Int(d[o + 1]) << 8 }
        let u32 = { (o: Int) -> Int in u16(o) | u16(o + 2) << 16 }
        var pos = 12, channels = 1, sr = 16000, bits = 16
        while pos + 8 <= d.count {
            let id = String(decoding: d[pos..<pos + 4], as: UTF8.self), size = u32(pos + 4), body = pos + 8
            if id == "fmt " { channels = u16(body + 2); sr = u32(body + 4); bits = u16(body + 14) }
            if id == "data" {
                guard bits == 16, channels > 0 else { return nil }
                let end = min(body + size, d.count), n = (end - body) / 2 / channels
                var out = [Float](repeating: 0, count: n)
                d.withUnsafeBytes { raw in
                    for i in 0..<n {
                        var acc: Float = 0
                        for ch in 0..<channels { acc += Float(raw.loadUnaligned(fromByteOffset: body + (i * channels + ch) * 2, as: Int16.self)) }
                        out[i] = acc / Float(channels) / 32768
                    }
                }
                return (out, sr)
            }
            pos = body + size + (size & 1)
        }
        return nil
    }

    static func write(_ x: [Float], sampleRate: Int) -> Data {
        var d = Data()
        func le<T: FixedWidthInteger>(_ v: T) { withUnsafeBytes(of: v.littleEndian) { d.append(contentsOf: $0) } }
        let n = x.count * 2
        d.append(contentsOf: Array("RIFF".utf8)); le(UInt32(36 + n)); d.append(contentsOf: Array("WAVEfmt ".utf8))
        le(UInt32(16)); le(UInt16(1)); le(UInt16(1)); le(UInt32(sampleRate)); le(UInt32(sampleRate * 2)); le(UInt16(2)); le(UInt16(16))
        d.append(contentsOf: Array("data".utf8)); le(UInt32(n))
        for s in x { le(Int16(max(-1, min(1, s)) * 32767)) }
        return d
    }
}
