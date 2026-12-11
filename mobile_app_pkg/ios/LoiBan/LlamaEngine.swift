// Hy-MT3-1.8B GGUF on llama.cpp (Metal). Same generation settings as the APK's llama-server:
// n_ctx 2048, greedy at temperature 0, repeat penalty over the last 64 tokens, at most 256 new tokens.
import Foundation
import llama

final class LlamaEngine {
    private let model: OpaquePointer
    private let ctx: OpaquePointer
    private let vocab: OpaquePointer
    let nCtx: Int32 = 2048
    /// Tokens whose KV entries are in `ctx`, in order. A new request decodes only what follows the
    /// prefix it shares with them (system prompt, instruction), so the first token comes sooner.
    private var cached: [llama_token] = []

    init(path: String) throws {
        llama_backend_init()
        var mp = llama_model_default_params()
        #if targetEnvironment(simulator)
        mp.n_gpu_layers = 0  // the simulator has no usable Metal for llama.cpp
        #else
        mp.n_gpu_layers = 99
        #endif
        guard let m = llama_model_load_from_file(path, mp) else { throw EngineError.load("llm: cannot load \(URL(fileURLWithPath: path).lastPathComponent)") }
        var cp = llama_context_default_params()
        cp.n_ctx = UInt32(nCtx)
        cp.n_batch = 512
        let threads = Int32(max(2, min(4, ProcessInfo.processInfo.activeProcessorCount - 2)))
        cp.n_threads = threads
        cp.n_threads_batch = threads
        guard let c = llama_init_from_model(m, cp) else { llama_model_free(m); throw EngineError.load("llm: cannot create context") }
        model = m; ctx = c; vocab = llama_model_get_vocab(m)
    }

    deinit { llama_free(ctx); llama_model_free(model) }

    /// The GGUF's own Jinja chat template (tokenizer.chat_template, as llama-cpp-python renders it on the
    /// server). llama.cpp's built-in "hunyuan-dense" template orders the tags differently, so it is not used.
    func prompt(_ messages: [(role: String, content: String)]) -> String {
        var rest = messages[...]
        var p = "<｜hy_begin▁of▁sentence｜>"
        if let first = messages.first, first.role == "system" {
            p += first.content + "<｜hy_place▁holder▁no▁3｜>"
            rest = messages.dropFirst()
        }
        for m in rest {
            if m.role == "user" { p += "<｜hy_User｜>" + m.content }
            else if m.role == "assistant" { p += "<｜hy_Assistant｜>" + m.content + "<｜hy_place▁holder▁no▁2｜>" }
        }
        return p + "<｜hy_Assistant｜>"
    }

    private func tokenize(_ text: String) -> [llama_token] {
        let utf8 = Array(text.utf8CString)
        var toks = [llama_token](repeating: 0, count: utf8.count + 8)
        var n = llama_tokenize(vocab, utf8, Int32(utf8.count - 1), &toks, Int32(toks.count), false, true)
        if n < 0 { toks = [llama_token](repeating: 0, count: Int(-n)); n = llama_tokenize(vocab, utf8, Int32(utf8.count - 1), &toks, Int32(toks.count), false, true) }
        var out = Array(toks.prefix(Int(max(n, 0))))
        if llama_vocab_get_add_bos(vocab), out.first != llama_vocab_bos(vocab) { out.insert(llama_vocab_bos(vocab), at: 0) }
        return out
    }

    /// Runs one completion; `onText` gets each new piece of decoded text. Returns the full text.
    @discardableResult
    func generate(messages: [(role: String, content: String)], maxTokens: Int, temperature: Float, repeatPenalty: Float,
                  onText: (String) -> Bool = { _ in true }) -> String {
        let started = Date()
        var tokens = tokenize(prompt(messages))
        let budget = Int(nCtx) - 8
        if tokens.count > budget - maxTokens { tokens = Array(tokens.suffix(max(1, budget - maxTokens))) }

        // Keep the KV of the shared prefix; always re-decode the last prompt token for fresh logits.
        let mem = llama_get_memory(ctx)
        var keep = min(zip(cached, tokens).prefix { $0 == $1 }.count, tokens.count - 1)
        if keep == 0 || !llama_memory_seq_rm(mem, 0, Int32(keep), -1) {
            llama_memory_clear(mem, true)
            keep = 0
        }
        cached = Array(tokens.prefix(keep))

        var i = keep
        while i < tokens.count {
            let n = min(512, tokens.count - i)
            let rc = tokens.withUnsafeMutableBufferPointer { llama_decode(ctx, llama_batch_get_one($0.baseAddress! + i, Int32(n))) }
            if rc != 0 { llama_memory_clear(mem, true); cached = []; return "" }
            i += n
        }
        cached = tokens
        NSLog("[llm] prompt %d tokens, reused %d, prefill %.0f ms", tokens.count, keep, Date().timeIntervalSince(started) * 1000)

        let smpl = llama_sampler_chain_init(llama_sampler_chain_default_params())!
        defer { llama_sampler_free(smpl) }
        llama_sampler_chain_add(smpl, llama_sampler_init_penalties(llama_vocab_n_tokens(vocab), 64, max(repeatPenalty, 1.0), 0, 0))
        if temperature <= 0 {
            llama_sampler_chain_add(smpl, llama_sampler_init_greedy())
        } else {
            llama_sampler_chain_add(smpl, llama_sampler_init_temp(temperature))
            llama_sampler_chain_add(smpl, llama_sampler_init_dist(UInt32.random(in: 0...UInt32.max)))
        }

        var pending: [UInt8] = [], full = ""
        var piece = [CChar](repeating: 0, count: 256)
        for _ in 0..<maxTokens {
            var tok = llama_sampler_sample(smpl, ctx, -1)
            if llama_vocab_is_eog(vocab, tok) { break }
            let n = llama_token_to_piece(vocab, tok, &piece, Int32(piece.count), 0, false)
            if n > 0 { pending += piece[0..<Int(n)].map { UInt8(bitPattern: $0) } }
            // emit only complete UTF-8 sequences
            if let s = String(validatingUTF8CString: pending), !s.isEmpty {
                pending.removeAll(); full += s
                if !onText(s) { break }
            }
            if llama_decode(ctx, llama_batch_get_one(&tok, 1)) != 0 { llama_memory_clear(mem, true); cached = []; break }
            cached.append(tok)
        }
        return full
    }
}

private extension String {
    init?(validatingUTF8CString bytes: [UInt8]) {
        guard let s = String(bytes: bytes, encoding: .utf8) else { return nil }
        self = s
    }
}

enum EngineError: Error, CustomStringConvertible {
    case load(String)
    var description: String { if case .load(let s) = self { return s }; return "error" }
}
