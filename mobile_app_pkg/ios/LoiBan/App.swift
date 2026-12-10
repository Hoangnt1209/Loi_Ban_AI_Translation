// Lời Bản for iOS: the shared web UI in a WKWebView, served with the AI endpoints by LocalServer
// on 127.0.0.1, so translation, speech recognition and Hmong speech all run on the phone, offline.
import AVFoundation
import SwiftUI
import WebKit

@main
struct LoiBanApp: App {
    init() {
        try? AVAudioSession.sharedInstance().setCategory(.playAndRecord, mode: .default, options: [.defaultToSpeaker, .allowBluetoothHFP])
        try? AVAudioSession.sharedInstance().setActive(true)
        Engines.shared.loadInBackground()
        do { try AppServer.shared.start() } catch { NSLog("server failed: %@", "\(error)") }
        UIApplication.shared.isIdleTimerDisabled = true  // keep the screen on during a conversation, as on Android
    }

    var body: some Scene {
        WindowGroup { WebView().ignoresSafeArea(.container, edges: .bottom).background(Color(red: 0.965, green: 0.957, blue: 0.937)) }
    }
}

enum AppServer { static let shared = LocalServer() }

struct WebView: UIViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        cfg.allowsInlineMediaPlayback = true
        cfg.mediaTypesRequiringUserActionForPlayback = []
        // The UI checks navigator.onLine before calling the AI endpoints; here they are on the phone,
        // so it is always "online". The "add to Home Screen" sheet is for Safari only.
        let js = """
        Object.defineProperty(Navigator.prototype, 'onLine', { get: () => true });
        Object.defineProperty(Navigator.prototype, 'standalone', { get: () => true });  // installed app, like a Home Screen PWA
        window.LOIBAN_IOS_APP = true;
        document.addEventListener('DOMContentLoaded', () => {
          const s = document.createElement('style');
          s.textContent = '#pwa-sheet-overlay,#pwa-banner{display:none!important}';
          document.head.appendChild(s);
        });
        """
        cfg.userContentController.addUserScript(WKUserScript(source: js, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let wv = WKWebView(frame: .zero, configuration: cfg)
        wv.uiDelegate = context.coordinator
        wv.navigationDelegate = context.coordinator
        wv.isOpaque = false
        wv.scrollView.contentInsetAdjustmentBehavior = .never
        #if DEBUG
        if #available(iOS 16.4, *) { wv.isInspectable = true }
        #endif
        wv.load(URLRequest(url: URL(string: "http://127.0.0.1:\(LocalServer.port)/index.html")!))
        return wv
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKUIDelegate, WKNavigationDelegate {
        // The local server may still be starting when the first page load goes out: try again shortly.
        func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
                webView.load(URLRequest(url: URL(string: "http://127.0.0.1:\(LocalServer.port)/index.html")!))
            }
        }

        // The microphone permission is asked once by iOS (NSMicrophoneUsageDescription); don't ask again per page.
        func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo,
                     type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
            decisionHandler(origin.host == "127.0.0.1" ? .grant : .deny)
        }
    }
}
