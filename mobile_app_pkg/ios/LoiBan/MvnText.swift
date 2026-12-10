// Text and audio front-ends, ported 1:1 from deploy/modal/mvn_text.py (itself ported from the Android app):
//   prepareTextForPiper <- VitsPiperEngineManager.prepareTextForPiper (TTS verbaliser + NFD)
//   trimForMong         <- DigitalSilence.trimForMong
//   quietGainForRetry   <- QuietSpeechGain.forRetry
import Foundation

enum MvnText {
    static let hmongDigits = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]

    static let caseSensitiveAcronyms: [(String, String)] = [
        (#"\bAI\b"#, "ây, ai"), (#"\bID\b"#, "ai, đi"), (#"\bIT\b"#, "ai, ti"), (#"\bSMS\b"#, "ét, em, ét"),
        (#"\bGPS\b"#, "gờ, pê, ét"), (#"\bATM\b"#, "a, tê, em"), (#"\bUSB\b"#, "u, ét, bê"),
    ]
    static let acronyms: [(String, String)] = [
        (#"\bCCCD\b"#, "căn cước công dân"), (#"\bCMND\b"#, "chứng minh nhân dân"), (#"\bUBND\b"#, "ủy ban nhân dân"),
        (#"\bBHYT\b"#, "bảo hiểm y tế"), (#"\bBHXH\b"#, "bảo hiểm xã hội"), (#"\bCSGT\b"#, "cảnh sát giao thông"),
        (#"\bCAX\b"#, "công an xã"), (#"\bSĐT\b"#, "số điện thoại"), (#"\bVNeID\b"#, "vi en e ai đi"), (#"\bOTP\b"#, "ô ti pi"),
        (#"\bQR\b"#, "kiu a"), (#"\bZalo\b"#, "da lô"), (#"\bWifi\b"#, "oai phai"), (#"\bWiFi\b"#, "oai phai"),
        (#"\bFacebook\b"#, "phây búc"), (#"\bWeChat\b"#, "uy chát"), (#"\bTelegram\b"#, "tê lê gram"),
        (#"\bBluetooth\b"#, "bờ lu tút"), (#"\bDataforlife\b"#, "đa ta pho lai"), (#"\bAI\b"#, "ây ai"), (#"\bAK\b"#, "a ca"),
        (#"\bCKC\b"#, "xê ca xê"), (#"\bGPS\b"#, "gờ pê ét"), (#"\bPDF\b"#, "pê đê ép"), (#"\bkm/h\b"#, "cây số mỗi giờ"),
        (#"\b4G\b"#, "plâuz, gờ"), (#"\b5G\b"#, "tsiz, gờ"), (#"\bA1\b"#, "a, iz"), (#"\bA2\b"#, "a, oz"),
        (#"\bB1\b"#, "bê, iz"), (#"\bB2\b"#, "bê, oz"), (#"\bkm\b"#, "cây số"), (#"\bkg\b"#, "cir"),
        (#"\bVNĐ\b"#, "đồng"), (#"\bVND\b"#, "đồng"),
    ]
    static let vnLetters: [String: String] = [
        "A": "a", "B": "bê", "C": "xê", "D": "dê", "E": "e", "F": "ép", "G": "gờ", "H": "hát", "K": "ca",
        "L": "lờ", "M": "mờ", "N": "nờ", "P": "pê", "S": "ét", "T": "tê", "U": "u", "V": "vê", "X": "ích",
        "Y": "i", "Z": "dét",
    ]

    static func hmongInt(_ n: Int) -> String {
        if n < 0 { return "âm " + hmongInt(-n) }
        if n < 10 { return hmongDigits[n] }
        if n < 20 { return n == 10 ? "câuv" : "câuv " + hmongDigits[n - 10] }
        if n < 100 { let (t, u) = n.quotientAndRemainder(dividingBy: 10); return hmongDigits[t] + " câuv" + (u == 0 ? "" : " " + hmongDigits[u]) }
        if n < 1000 {
            let (h, r) = n.quotientAndRemainder(dividingBy: 100)
            if r == 0 { return hmongDigits[h] + " pua" }
            if r < 10 { return hmongDigits[h] + " pua xông " + hmongDigits[r] }
            return hmongDigits[h] + " pua " + hmongInt(r)
        }
        if n < 1_000_000 { let (k, r) = n.quotientAndRemainder(dividingBy: 1000); return hmongInt(k) + " cxênhz" + (r == 0 ? "" : " " + hmongInt(r)) }
        if n < 1_000_000_000 { let (m, r) = n.quotientAndRemainder(dividingBy: 1_000_000); return hmongInt(m) + " triệu" + (r == 0 ? "" : " " + hmongInt(r)) }
        return String(n).compactMap { $0.wholeNumberValue }.map { hmongDigits[$0] }.joined(separator: " ")
    }

    static func spellDigits(_ digits: String) -> String {
        let clean = digits.compactMap { $0.isASCII ? $0.wholeNumberValue : nil }
        let n = clean.count
        var out = ""
        for (i, d) in clean.enumerated() {
            if i > 0 { out += ((n == 10 || n == 11) && (i == 4 || i == 7)) || (n >= 12 && i % 3 == 0) ? ", " : " " }
            out += hmongDigits[d]
        }
        return out
    }

    // Python's re.ASCII \b and \d: digits/word chars limited to ASCII, like Java's defaults.
    private static func asciiBounds(_ p: String) -> String {
        p.replacingOccurrences(of: #"\b"#, with: #"(?:(?<![A-Za-z0-9_])(?=[A-Za-z0-9_])|(?<=[A-Za-z0-9_])(?![A-Za-z0-9_]))"#)
            .replacingOccurrences(of: #"\d"#, with: "[0-9]")
            .replacingOccurrences(of: #"\D"#, with: "[^0-9]")
    }

    static func sub(_ pattern: String, _ s: String, ascii: Bool = true, caseInsensitive: Bool = false, _ fn: ([String?]) -> String) -> String {
        let re = try! NSRegularExpression(pattern: ascii ? asciiBounds(pattern) : pattern, options: caseInsensitive ? [.caseInsensitive] : [])
        let ns = s as NSString
        var out = "", last = 0
        for m in re.matches(in: s, range: NSRange(location: 0, length: ns.length)) {
            out += ns.substring(with: NSRange(location: last, length: m.range.location - last))
            let groups: [String?] = (0..<m.numberOfRanges).map { m.range(at: $0).location == NSNotFound ? nil : ns.substring(with: m.range(at: $0)) }
            out += fn(groups)
            last = m.range.location + m.range.length
        }
        return out + ns.substring(from: last)
    }

    static func rep(_ pattern: String, _ s: String, _ template: String, ascii: Bool = true, caseInsensitive: Bool = false) -> String {
        let re = try! NSRegularExpression(pattern: ascii ? asciiBounds(pattern) : pattern, options: caseInsensitive ? [.caseInsensitive] : [])
        return re.stringByReplacingMatches(in: s, range: NSRange(location: 0, length: (s as NSString).length), withTemplate: template)
    }

    static func prepareTextForPiper(_ text: String) -> String {
        var s = text.precomposedStringWithCanonicalMapping.trimmingCharacters(in: .whitespacesAndNewlines)
        if s.isEmpty { return "" }
        // Python applies these with Unicode \b (default flags), so no ASCII rewrite here.
        for (p, r) in caseSensitiveAcronyms { s = rep(p, s, r, ascii: false) }
        for (p, r) in acronyms { s = rep(p, s, r, ascii: false, caseInsensitive: true) }
        let int = { (x: String?) in hmongInt(Int(x ?? "0") ?? 0) }
        s = sub(#"\b(\d{2})([A-Za-z])(\d?)-(\d{3})\.(\d{2})\b"#, s) { g in
            var p = spellDigits(g[1]!) + " " + (vnLetters[g[2]!.uppercased()] ?? g[2]!.lowercased())
            if let d = g[3], !d.isEmpty { p += " " + spellDigits(d) }
            return p + ", " + spellDigits(g[4]!) + ", " + spellDigits(g[5]!)
        }
        s = sub(#"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b"#, s) { g in "\(int(g[1])), hli \(int(g[2])), shông \(int(g[3]))" }
        s = sub(#"\b(\d{1,2})/(\d{1,2})\b"#, s) { g in "\(int(g[1])), hli \(int(g[2]))" }
        s = sub(#"\b(\d{1,2}):(\d{2})\b"#, s) { g in int(g[1]) + " xour" + (Int(g[2]!) == 0 ? "" : " \(int(g[2])) phút") }
        s = sub(#"\b\d{10,16}\b"#, s) { g in spellDigits(g[0]!) }
        s = sub(#"\b0\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}\b"#, s) { g in spellDigits(g[0]!) }
        s = rep(#"\b(\d{1,3})\.(\d{3})\.(\d{3})\b"#, s, "$1$2$3")
        s = rep(#"\b(\d{1,3})\.(\d{3})\b"#, s, "$1$2")
        s = rep(#"(\d)\s*đ\b"#, s, "$1 đồng", ascii: false)
        s = rep(#"(\d+(?:,\d+)?)\s*°\s*[Cc]\b"#, s, "$1 độ xê", ascii: false)
        s = s.replacingOccurrences(of: "°", with: " độ ")
        s = sub(#"(\d+),(\d+)\s*%"#, s) { g in "\(int(g[1])) phẩy \(int(g[2])) fênhv pua" }
        s = sub(#"(\d+)\s*%"#, s) { g in "\(int(g[1])) fênhv pua" }
        s = sub(#"(\d+),(\d+)"#, s) { g in "\(int(g[1])) phẩy \(int(g[2]))" }
        s = sub(#"\b(\d{1,9})\b"#, s) { g in int(g[1]) }
        for c in ["/", "(", ")"] { s = s.replacingOccurrences(of: c, with: ", ") }
        s = s.replacingOccurrences(of: " - ", with: ", ")
        s = rep(#"\s*,\s*,+"#, s, ", ", ascii: false)
        s = rep(#"\s+"#, s, " ", ascii: false).trimmingCharacters(in: .whitespaces)
        return s.lowercased().decomposedStringWithCanonicalMapping
    }

    static let pcmLSB: Float = 1.0 / 32768

    /// Drop long digital-zero lead/tail and shorten long digital pauses, as the APK does.
    static func trimForMong(_ x: [Float], sr: Int) -> [Float] {
        let silent = x.map { abs($0) <= pcmLSB }
        guard let first = silent.firstIndex(of: false), let lastLoud = silent.lastIndex(of: false) else { return x }
        let start = first < sr * 8 / 100 ? 0 : first
        let endLoud = lastLoud + 1
        let end = x.count - endLoud < sr * 3 / 4 ? x.count : endLoud
        let out = Array(x[start..<end]), sil = Array(silent[start..<end])
        let minPause = sr * 115 / 100, keep = sr * 4 / 100
        var pieces: [ArraySlice<Float>] = [], pos = 0, last = 0
        let n = out.count
        while pos < n {
            if !sil[pos] { pos += 1; continue }
            let st = pos
            while pos < n && sil[pos] { pos += 1 }
            if st > 0 && pos < n && pos - st >= minPause {
                pieces.append(out[last..<min(st + keep, n)])
                last = pos
            }
        }
        if pieces.isEmpty { return out }
        pieces.append(out[last...])
        return pieces.flatMap { $0 }
    }

    static func quietGainForRetry(_ x: [Float], sr: Int) -> [Float] {
        let frame = sr / 50
        if frame == 0 || x.count / frame < 20 { return x }
        let peak = x.map { abs($0) }.max() ?? 0
        if peak < 0.003 || peak >= 0.05 { return x }
        let frames = x.count / frame
        var levels = (0..<frames).map { f -> Double in
            var acc = 0.0
            for i in f * frame..<(f + 1) * frame { acc += Double(x[i]) * Double(x[i]) }
            return (acc / Double(frame)).squareRoot()
        }
        levels.sort()
        if levels[frames * 9 / 10] < 2.5 * max(levels[frames / 5], 0.0004) { return x }
        let g = min(36.0, 0.55 / Double(peak))
        return x.map { Float(Double($0) * g) }
    }
}
