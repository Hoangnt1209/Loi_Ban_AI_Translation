package vn.caobang.police.monglink;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.Settings;
import android.content.res.AssetFileDescriptor;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.util.Log;
import org.json.JSONObject;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import com.getcapacitor.BridgeActivity;
import java.util.ArrayList;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends BridgeActivity implements TextToSpeech.OnInitListener {

    private static final String TAG = "MainActivity";
    private static final ExecutorService SPEECH_DECODER = Executors.newSingleThreadExecutor();
    private static final ExecutorService TTS_EXECUTOR = Executors.newSingleThreadExecutor();
    private SpeechRecognizer speechRecognizer;
    private TextToSpeech tts;
    private MediaPlayer mediaPlayer;
    private boolean ttsReady = false;
    private volatile String activeSpeechId;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // 1. Äá»“ng bá»™ mÃ u ná»n WebView vá»›i splash chÃ­nh thá»©c, trÃ¡nh nhÃ¡y mÃ u khi má»Ÿ app.
        WebView webView = getBridge().getWebView();
        if (webView != null) {
            webView.setBackgroundColor(android.graphics.Color.parseColor("#F6F4EF"));
            WebSettings webSettings = webView.getSettings();
            webSettings.setJavaScriptEnabled(true);
            webSettings.setDomStorageEnabled(true);
            webSettings.setAllowFileAccess(true);
            webSettings.setAllowContentAccess(true);
            webSettings.setMediaPlaybackRequiresUserGesture(false);
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.KITKAT) {
                WebView.setWebContentsDebuggingEnabled(true);
            }
            webView.addJavascriptInterface(new LlamaBridge(), "AndroidLlama");
        }

        // 2. Láº¯ng nghe sá»± kiá»‡n WebView
        getBridge().addWebViewListener(new com.getcapacitor.WebViewListener() {
            @Override
            public void onPageStarted(WebView v) {
                Log.i(TAG, "[WebView] Báº¯t Ä‘áº§u náº¡p trang: " + (v != null ? v.getUrl() : "null"));
            }
            @Override
            public void onPageLoaded(WebView v) {
                Log.i(TAG, "[âœ“] [WebView] Náº¡p trang thÃ nh cÃ´ng: " + (v != null ? v.getUrl() : "null"));
            }
            @Override
            public void onReceivedError(WebView v) {
                Log.e(TAG, "[!] [WebView] Lá»—i táº£i URL: " + (v != null ? v.getUrl() : "null"));
            }
        });

        // 3. Không khởi tạo Android Native TextToSpeech backup (dùng 100% Piper VITS offline Mông & Việt giọng Nam)

        // 4. Chá»‰ xin quyá»n ghi Ã¢m microphone (KHÃ”NG nháº£y activity xin ALL_FILES)
        checkAndRequestAudioPermission();

        // 5. Khởi động 5 AI Engine ngoại tuyến có phân tầng để tránh 24 luồng tranh cache lúc nạp model (giảm ~4s thời gian mở app)
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
            new Thread(() -> {
                Log.i(TAG, "[*] Bắt đầu khởi động các AI Engine ngoại tuyến (staggered fast-boot)...");
                try {
                    // Ưu tiên khởi chạy Llama Server trước (nặng nhất: 1.24GB + CPU_REPACK)
                    LlamaEngineManager.initAndStart(MainActivity.this);
                    SpeechEndpointDetector.init(getAssets());
                    // Chờ 350ms để Llama mmap/header xong rồi nạp nhóm ONNX 1 (VI ASR + Hmong TTS)
                    try { Thread.sleep(350); } catch (InterruptedException ignored) {}
                    ZipformerViEngineManager.init(getApplicationContext());
                    VitsPiperEngineManager.init(MainActivity.this);
                    // Chờ 350ms nạp nốt nhóm ONNX 2 (Hmong ASR + VI TTS) — không nghẽn L2/L3 cache
                    try { Thread.sleep(350); } catch (InterruptedException ignored) {}
                    ZipformerEngineManager.init(getApplicationContext());
                    VitsPiperViEngineManager.init(MainActivity.this);
                } catch (Exception ex) {
                    Log.e(TAG, "[!] Lỗi nạp AI Engine: " + ex.getMessage());
                }
            }).start();
        }, 30);
    }

    @Override
    public void onInit(int status) {
        if (status == TextToSpeech.SUCCESS && tts != null) {
            int result = tts.setLanguage(new Locale("vi", "VN"));
            if (result == TextToSpeech.LANG_MISSING_DATA || result == TextToSpeech.LANG_NOT_SUPPORTED) {
                tts.setLanguage(Locale.getDefault());
            }
            ttsReady = true;
            tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                @Override public void onStart(String utteranceId) {}
                @Override public void onDone(String utteranceId) { completeNativeSpeech(utteranceId); }
                @Override public void onError(String utteranceId) { completeNativeSpeech(utteranceId, "failed"); }
                @Override public void onStop(String utteranceId, boolean interrupted) { completeNativeSpeech(utteranceId, "cancelled"); }
            });
            Log.i(TAG, "[âœ“] Native TextToSpeech Ä‘Ã£ sáºµn sÃ ng!");
        } else {
            Log.w(TAG, "[!] TextToSpeech onInit status: " + status);
        }
    }

    @Override
    public void onResume() {
        super.onResume();
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        LlamaEngineManager.stop();
        VitsPiperEngineManager.stop();
        VitsPiperViEngineManager.stop();
        if (speechRecognizer != null) {
            speechRecognizer.destroy();
            speechRecognizer = null;
        }
        if (tts != null) {
            tts.stop();
            tts.shutdown();
            tts = null;
        }
        if (mediaPlayer != null) {
            try {
                mediaPlayer.release();
            } catch (Exception ignored) {}
            mediaPlayer = null;
        }
    }

    private void checkAndRequestAudioPermission() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO)
                != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, new String[]{Manifest.permission.RECORD_AUDIO}, 102);
        }
    }

    // KhÃ´ng cáº§n xin quyá»n bá»™ nhá»› (Storage) vÃ¬ toÃ n bá»™ model vÃ  audio náº±m trong APK vÃ  bá»™ nhá»› private cá»§a app.

    public void startNativeSpeech(String lang) {
        runOnUiThread(() -> {
            if (speechRecognizer != null) {
                speechRecognizer.destroy();
            }
            if (!SpeechRecognizer.isRecognitionAvailable(this)) {
                sendToWeb("window.dispatchEvent(new CustomEvent('speechError', { detail: { error: 'not_available' } }));");
                return;
            }

            speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this);
            Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, lang.equals("vi") ? "vi-VN" : lang);
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);

            speechRecognizer.setRecognitionListener(new RecognitionListener() {
                @Override
                public void onReadyForSpeech(Bundle params) {
                    sendToWeb("window.dispatchEvent(new CustomEvent('speechState', { detail: { state: 'listening' } }));");
                }
                @Override public void onBeginningOfSpeech() {}
                @Override public void onRmsChanged(float rmsdB) {}
                @Override public void onBufferReceived(byte[] buffer) {}
                @Override
                public void onEndOfSpeech() {
                    sendToWeb("window.dispatchEvent(new CustomEvent('speechState', { detail: { state: 'processing' } }));");
                }
                @Override
                public void onError(int error) {
                    sendToWeb("window.dispatchEvent(new CustomEvent('speechError', { detail: { error: " + error + " } }));");
                }
                @Override
                public void onResults(Bundle results) {
                    ArrayList<String> matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
                    if (matches != null && !matches.isEmpty()) {
                        String text = matches.get(0).replace("'", "\\'").replace("\n", " ").trim();
                        sendToWeb("window.dispatchEvent(new CustomEvent('speechResult', { detail: { text: '" + text + "' } }));");
                    } else {
                        sendToWeb("window.dispatchEvent(new CustomEvent('speechResult', { detail: { text: '' } }));");
                    }
                }
                @Override
                public void onPartialResults(Bundle partialResults) {
                    if (partialResults != null) {
                        ArrayList<String> partial = partialResults.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
                        if (partial != null && !partial.isEmpty()) {
                            String text = partial.get(0).replace("'", "\\'").replace("\n", " ").trim();
                            if (!text.isEmpty()) {
                                sendToWeb("window.dispatchEvent(new CustomEvent('speechPartialResult', { detail: { text: '" + text + "' } }));");
                            }
                        }
                    }
                }
                @Override public void onEvent(int eventType, Bundle params) {}
            });
            speechRecognizer.startListening(intent);
        });
    }

    public void stopNativeSpeech() {
        runOnUiThread(() -> {
            if (speechRecognizer != null) {
                speechRecognizer.stopListening();
            }
        });
    }

    private void sendToWeb(String js) {
        runOnUiThread(() -> {
            WebView webView = getBridge().getWebView();
            if (webView != null) {
                webView.evaluateJavascript(js, null);
            }
        });
    }

    public class LlamaBridge {
        @JavascriptInterface
        public void setKeepScreenOn(boolean enabled) {
            runOnUiThread(() -> {
                if (enabled) {
                    getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                } else {
                    getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                }
            });
        }

        @JavascriptInterface
        public boolean isAiReady() {
            boolean llamaOk = LlamaEngineManager.isRunning;
            boolean asrHmongOk = ZipformerEngineManager.isReady() || ZipformerEngineManager.hasError;
            boolean asrViOk = ZipformerViEngineManager.isReady() || ZipformerViEngineManager.hasError;
            boolean ttsHmongOk = VitsPiperEngineManager.isReady() || VitsPiperEngineManager.hasError;
            boolean ttsViOk = VitsPiperViEngineManager.isReady() || VitsPiperViEngineManager.hasError;
            return llamaOk && asrHmongOk && asrViOk && ttsHmongOk && ttsViOk;
        }

        @JavascriptInterface
        public int getAiLoadProgress() {
            int pct = 0;
            if (ZipformerViEngineManager.isReady() || ZipformerViEngineManager.hasError) pct += 15;
            if (ZipformerEngineManager.isReady() || ZipformerEngineManager.hasError) pct += 15;
            if (VitsPiperEngineManager.isReady() || VitsPiperEngineManager.hasError) pct += 10;
            if (VitsPiperViEngineManager.isReady() || VitsPiperViEngineManager.hasError) pct += 10;
            int llmPart = LlamaEngineManager.isRunning
                    ? 50
                    : Math.max(0, Math.min(48, (LlamaEngineManager.loadProgress * 50) / 100));
            pct += llmPart;
            return isAiReady() ? 100 : Math.min(99, pct);
        }

        @JavascriptInterface
        public String getAiOverallStatus() {
            if (!ZipformerViEngineManager.isReady() && !ZipformerViEngineManager.hasError) {
                return ZipformerViEngineManager.statusMessage;
            }
            if (!ZipformerEngineManager.isReady() && !ZipformerEngineManager.hasError) {
                return ZipformerEngineManager.statusMessage;
            }
            if (!VitsPiperEngineManager.isReady() && !VitsPiperEngineManager.hasError) {
                return VitsPiperEngineManager.statusMessage;
            }
            if (!VitsPiperViEngineManager.isReady() && !VitsPiperViEngineManager.hasError) {
                return VitsPiperViEngineManager.statusMessage;
            }
            if (!LlamaEngineManager.isRunning) {
                return LlamaEngineManager.statusMessage;
            }
            return "READY";
        }

        @JavascriptInterface
        public String getStatus() {
            return LlamaEngineManager.statusMessage;
        }

        @JavascriptInterface
        public boolean isRunning() {
            return LlamaEngineManager.isRunning;
        }

        @JavascriptInterface
        public String getModelPath() {
            return LlamaEngineManager.detectedModelPath;
        }

        @JavascriptInterface
        public boolean hasRoleAdapter() {
            return LlamaEngineManager.roleAdapterReady;
        }

        @JavascriptInterface
        public boolean hasDialogueAdapter() {
            return LlamaEngineManager.dialogueAdapterReady;
        }

        @JavascriptInterface
        public boolean hasForwardAdapter() {
            return LlamaEngineManager.forwardAdapterReady;
        }

        @JavascriptInterface
        public void rescan() {
            LlamaEngineManager.initAndStart(MainActivity.this);
        }

        @JavascriptInterface
        public void openPermissionSettings() {
            try {
                Intent intent = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                intent.setData(Uri.parse("package:" + getPackageName()));
                startActivity(intent);
            } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public void startListening(String lang) {
            startNativeSpeech(lang);
        }

        @JavascriptInterface
        public void stopListening() {
            stopNativeSpeech();
        }

        @JavascriptInterface
        public boolean beginSpeechEndpointDetection() {
            return SpeechEndpointDetector.begin();
        }

        @JavascriptInterface
        public int detectSpeechEndpoint(String base64Pcm) {
            return SpeechEndpointDetector.acceptPcm(base64Pcm);
        }

        @JavascriptInterface
        public boolean beginLiveAsr(String direction) {
            return "hmong_to_vi".equals(direction)
                    ? ZipformerEngineManager.startLiveStream()
                    : ZipformerViEngineManager.startLiveStream();
        }

        @JavascriptInterface
        public String feedLiveAsrPcm(String base64Pcm, String direction) {
            return "hmong_to_vi".equals(direction)
                    ? ZipformerEngineManager.feedLivePcmBase64(base64Pcm)
                    : ZipformerViEngineManager.feedLivePcmBase64(base64Pcm);
        }

        @JavascriptInterface
        public String finishLiveAsr(String direction) {
            return "hmong_to_vi".equals(direction)
                    ? ZipformerEngineManager.finishLiveStream()
                    : ZipformerViEngineManager.finishLiveStream();
        }

        @JavascriptInterface
        public void cancelLiveAsr(String direction) {
            if ("hmong_to_vi".equals(direction)) {
                ZipformerEngineManager.cancelLiveStream();
            } else {
                ZipformerViEngineManager.cancelLiveStream();
            }
        }

        @JavascriptInterface
        public String getSpeechRecognizerState(String direction) {
            boolean hmong = "hmong_to_vi".equals(direction);
            boolean ready = hmong ? ZipformerEngineManager.isReady() : ZipformerViEngineManager.isReady();
            boolean failed = hmong ? ZipformerEngineManager.hasError : ZipformerViEngineManager.hasError;
            return ready ? "ready" : failed ? "unavailable" : "loading";
        }

        @JavascriptInterface
        public String transcribeHmongWav(String base64Wav) {
            // Streaming Zipformer ASR Chữ Mông Việt Nam (Sherpa-ONNX) — chờ tối đa 12s nếu mới mở app
            long waitStart = System.currentTimeMillis();
            while (!ZipformerEngineManager.isReady() && !ZipformerEngineManager.hasError
                    && (System.currentTimeMillis() - waitStart < 12000)) {
                try { Thread.sleep(100); } catch (InterruptedException ignored) { break; }
            }
            if (ZipformerEngineManager.isReady()) {
                return ZipformerEngineManager.transcribeWavBase64(MainActivity.this, base64Wav).text();
            }
            return "";
        }

        @JavascriptInterface
        public String transcribeHmongWavResult(String base64Wav) {
            if (!ZipformerEngineManager.isReady()) return "{}";
            ZipformerEngineManager.Transcription result =
                    ZipformerEngineManager.transcribeWavBase64(MainActivity.this, base64Wav);
            String suggestion = result.suggestion() == null ? "null" : JSONObject.quote(result.suggestion());
            return "{\"text\":" + JSONObject.quote(result.text()) + ",\"needsReview\":" + result.needsReview()
                    + ",\"suggestion\":" + suggestion + ",\"nameNeedsReview\":" + result.nameNeedsReview()
                    + ",\"quantityNeedsReview\":" + result.quantityNeedsReview()
                    + ",\"uncertainWords\":" + (result.uncertainWords() == null ? "null" : JSONObject.quote(result.uncertainWords())) + "}";
        }

        @JavascriptInterface
        public void transcribeWavAsync(String id, String base64Wav, String direction) {
            dispatchAsr(id, base64Wav, direction, "");
        }

        @JavascriptInterface
        public void retranscribeViWavAsync(String id, String base64Wav, String pass) {
            dispatchAsr(id, base64Wav, "vi_to_hmong", pass);
        }

        private void dispatchAsr(String id, String base64Wav, String direction, String pass) {
            SPEECH_DECODER.execute(() -> {
                String result = "{}";
                try {
                    if ("hmong_to_vi".equals(direction)) {
                        result = transcribeHmongWavResult(base64Wav);
                    } else if ("vi_to_hmong".equals(direction)) {
                        String text = switch (pass) {
                            case "" -> transcribeViWav(base64Wav);
                            case "transcribeViWavAtPause" -> transcribeViWavAtPause(base64Wav);
                            case "transcribeViAppointmentWav" -> transcribeViAppointmentWav(base64Wav);
                            case "transcribeViMarketWav" -> transcribeViMarketWav(base64Wav);
                            default -> "";
                        };
                        result = "{\"text\":" + JSONObject.quote(text) + "}";
                    }
                } catch (RuntimeException error) {
                    Log.w(TAG, "Offline speech decoding failed", error);
                }
                if (!isDestroyed()) {
                    sendToWeb("window.dispatchEvent(new CustomEvent('nativeAsrFinished', { detail: { id: "
                            + JSONObject.quote(id) + ", result: " + result + " } }));");
                }
            });
        }

        @JavascriptInterface
        public String transcribeViWav(String base64Wav) {
            // Streaming Zipformer Tiếng Việt — chờ tối đa 12s nếu mới mở app
            long waitStart = System.currentTimeMillis();
            while (!ZipformerViEngineManager.isReady() && !ZipformerViEngineManager.hasError
                    && (System.currentTimeMillis() - waitStart < 12000)) {
                try { Thread.sleep(100); } catch (InterruptedException ignored) { break; }
            }
            if (ZipformerViEngineManager.isReady()) {
                String text = ZipformerViEngineManager.transcribeWavBase64(MainActivity.this, base64Wav);
                if (text != null && !text.isEmpty()) {
                    return text;
                }
            }
            return "";
        }

        @JavascriptInterface
        public String transcribeViWavAtPause(String base64Wav) {
            return ZipformerViEngineManager.isReady()
                    ? ZipformerViEngineManager.transcribeWavBase64(MainActivity.this, base64Wav, true)
                    : "";
        }

        @JavascriptInterface
        public String transcribeViAppointmentWav(String base64Wav) {
            return ZipformerViEngineManager.transcribeAppointmentWav(MainActivity.this, base64Wav);
        }

        @JavascriptInterface
        public String transcribeViMarketWav(String base64Wav) {
            return ZipformerViEngineManager.transcribeMarketWav(MainActivity.this, base64Wav);
        }

        @JavascriptInterface
        public void preSynthesizeNative(String text, String lang, float rate, boolean shortTail) {
            if (text == null || text.trim().isEmpty()) return;
            boolean isVietnamese = "vi".equalsIgnoreCase(lang) || "vi-VN".equalsIgnoreCase(lang);
            float effectiveRate = (rate > 0) ? rate : 1.0f;
            if (!isVietnamese) {
                VitsPiperEngineManager.preSynthesize(MainActivity.this, text, effectiveRate, shortTail);
            } else {
                VitsPiperViEngineManager.preSynthesize(MainActivity.this, text, effectiveRate, shortTail);
            }
        }

        @JavascriptInterface
        public boolean speakNative(String text, String lang, float rate, float pitch, String playbackId) {
            return speakNativeStreaming(text, lang, rate, pitch, playbackId, false);
        }

        @JavascriptInterface
        public boolean speakNativeStreaming(String text, String lang, float rate, float pitch, String playbackId, boolean shortTail) {
            stopPlaybackOnly();
            activeSpeechId = playbackId;
            final boolean isVietnamese = "vi".equalsIgnoreCase(lang) || "vi-VN".equalsIgnoreCase(lang);
            final float effectiveRate = (rate > 0) ? rate : 1.0f;

            // Dispatch Piper VITS synthesis + playback on dedicated background thread so the WebView JS thread
            // NEVER freezes during SSE token streaming (LLM text keeps streaming live while TTS speaks!).
            TTS_EXECUTOR.execute(() -> {
                if (playbackId == null || !playbackId.equals(activeSpeechId) || isDestroyed()) {
                    return;
                }
                if (!isVietnamese) {
                    long waitStart = System.currentTimeMillis();
                    while (!VitsPiperEngineManager.isReady() && !VitsPiperEngineManager.hasError
                            && playbackId.equals(activeSpeechId)
                            && (System.currentTimeMillis() - waitStart < 8000)) {
                        try { Thread.sleep(100); } catch (InterruptedException ignored) { break; }
                    }
                    if (!playbackId.equals(activeSpeechId)) return;
                    boolean vitsSuccess = VitsPiperEngineManager.speakPhonetic(
                            MainActivity.this, text, effectiveRate, shortTail, () -> completeNativeSpeech(playbackId));
                    if (vitsSuccess) {
                        Log.i(TAG, "[✓] Phát giọng Mông bản địa Piper VITS Voice-1 thành công: " + text);
                        return;
                    }
                    Log.w(TAG, "[!] Piper VITS Voice-1 chưa sẵn sàng cho tiếng Mông.");
                    completeNativeSpeech(playbackId, "failed");
                    return;
                }

                long waitStart = System.currentTimeMillis();
                while (!VitsPiperViEngineManager.isReady() && !VitsPiperViEngineManager.hasError
                        && playbackId.equals(activeSpeechId)
                        && (System.currentTimeMillis() - waitStart < 8000)) {
                    try { Thread.sleep(100); } catch (InterruptedException ignored) { break; }
                }
                if (!playbackId.equals(activeSpeechId)) return;
                if (VitsPiperViEngineManager.isReady()) {
                    boolean viVitsOk = VitsPiperViEngineManager.speak(
                            MainActivity.this, text, effectiveRate, shortTail, () -> completeNativeSpeech(playbackId));
                    if (viVitsOk) {
                        Log.i(TAG, "[✓] Phát giọng Nam Tiếng Việt Piper VITS (diemdam) thành công: " + text);
                        return;
                    }
                }
                Log.w(TAG, "[!] Piper VITS Tiếng Việt (diemdam) chưa sẵn sàng.");
                completeNativeSpeech(playbackId, "failed");
            });
            return true;
        }

        private void stopPlaybackOnly() {
            String stoppedId = activeSpeechId;
            activeSpeechId = null;
            // Only interrupt/flush AudioTrack if a prior utterance is STILL playing;
            // when a prior streaming chunk finished naturally (stoppedId == null), keep AudioTrack open for 0ms gap!
            if (stoppedId != null) {
                VitsPiperEngineManager.stopPlaybackOnly();
                VitsPiperViEngineManager.stopPlaybackOnly();
                runOnUiThread(() -> {
                    if (tts != null) {
                        tts.stop();
                    }
                    if (mediaPlayer != null && mediaPlayer.isPlaying()) {
                        mediaPlayer.stop();
                    }
                });
                dispatchNativeSpeechFinished(stoppedId, "cancelled");
            }
        }

        @JavascriptInterface
        public void stopSpeaking() {
            String stoppedId = activeSpeechId;
            activeSpeechId = null;
            VitsPiperEngineManager.stop();
            VitsPiperViEngineManager.stop();
            runOnUiThread(() -> {
                if (tts != null) {
                    tts.stop();
                }
                if (mediaPlayer != null && mediaPlayer.isPlaying()) {
                    mediaPlayer.stop();
                }
            });
            if (stoppedId != null) dispatchNativeSpeechFinished(stoppedId, "cancelled");
        }

        @JavascriptInterface
        public String getBundlesInfo() {
            return LanguageBundleManager.getBundlesStatusJson(getApplicationContext());
        }

        @JavascriptInterface
        public String scanLocalBundleZips() {
            return LanguageBundleManager.scanLocalBundleZipsJson(getApplicationContext());
        }

        @JavascriptInterface
        public String installLocalBundle(String zipPath) {
            if (zipPath == null || zipPath.trim().isEmpty()) {
                return new LanguageBundleManager.InstallResult(false, "", "", "Đường dẫn gói .zip trống").toJson();
            }
            java.io.File bundlesRoot = LanguageBundleManager.getBundlesRoot(getApplicationContext());
            LanguageBundleManager.InstallResult res =
                    LanguageBundleManager.installBundleFromZip(bundlesRoot, new java.io.File(zipPath));
            if (res.ok) {
                LanguageBundleManager.setActiveBundleId(bundlesRoot, res.bundleId);
                ZipformerEngineManager.reload(getApplicationContext());
                VitsPiperEngineManager.reload(MainActivity.this);
            }
            return res.toJson();
        }

        @JavascriptInterface
        public boolean activateBundle(String bundleId) {
            boolean ok = LanguageBundleManager.setActiveBundleId(
                    LanguageBundleManager.getBundlesRoot(getApplicationContext()), bundleId);
            if (ok) {
                ZipformerEngineManager.reload(getApplicationContext());
                VitsPiperEngineManager.reload(MainActivity.this);
            }
            return ok;
        }

        @JavascriptInterface
        public boolean deleteBundle(String bundleId) {
            boolean wasActive = bundleId != null
                    && bundleId.equals(LanguageBundleManager.getActiveBundleId(getApplicationContext()));
            boolean ok = LanguageBundleManager.deleteBundle(
                    LanguageBundleManager.getBundlesRoot(getApplicationContext()), bundleId);
            if (ok && wasActive) {
                ZipformerEngineManager.reload(getApplicationContext());
                VitsPiperEngineManager.reload(MainActivity.this);
            }
            return ok;
        }

        @JavascriptInterface
        public boolean playNativeAudioFile(String relativePath, String playbackId) {
            try {
                String stoppedId = activeSpeechId;
                activeSpeechId = null;
                VitsPiperEngineManager.stop();
            VitsPiperViEngineManager.stop();
                runOnUiThread(() -> {
                    if (tts != null) tts.stop();
                });
                if (stoppedId != null) dispatchNativeSpeechFinished(stoppedId, "cancelled");
                activeSpeechId = playbackId;
                String cleanPath = relativePath.startsWith("/") ? relativePath.substring(1) : relativePath;
                String assetPath = cleanPath.startsWith("public/") ? cleanPath : "public/" + cleanPath;
                if (mediaPlayer != null) {
                    try {
                        mediaPlayer.reset();
                    } catch (Exception ignored) {}
                } else {
                    mediaPlayer = new MediaPlayer();
                }
                mediaPlayer.setAudioAttributes(new AudioAttributes.Builder()
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .build());
                try (AssetFileDescriptor afd = getAssets().openFd(assetPath)) {
                    mediaPlayer.setDataSource(afd.getFileDescriptor(), afd.getStartOffset(), afd.getLength());
                }
                mediaPlayer.setVolume(1.0f, 1.0f);
                mediaPlayer.setOnCompletionListener(player -> completeNativeSpeech(playbackId));
                mediaPlayer.setOnErrorListener((player, what, extra) -> {
                    completeNativeSpeech(playbackId, "failed");
                    return true;
                });
                mediaPlayer.prepare();
                mediaPlayer.start();
                Log.i(TAG, "[âœ“] Äang phÃ¡t audio gá»‘c báº£n Ä‘á»‹a tá»« assets: " + assetPath);
                return true;
            } catch (Exception e) {
                Log.w(TAG, "[!] KhÃ´ng thá»ƒ phÃ¡t file Ã¢m thanh: " + relativePath + ": " + e.getMessage());
                if (playbackId.equals(activeSpeechId)) activeSpeechId = null;
                return false;
            }
        }
    }

    private void completeNativeSpeech(String playbackId) {
        completeNativeSpeech(playbackId, "played");
    }

    private void completeNativeSpeech(String playbackId, String status) {
        if (playbackId == null || !playbackId.equals(activeSpeechId)) return;
        activeSpeechId = null;
        dispatchNativeSpeechFinished(playbackId, status);
    }

    private void dispatchNativeSpeechFinished(String playbackId, String status) {
        String encodedId = JSONObject.quote(playbackId);
        String encodedStatus = JSONObject.quote(status);
        sendToWeb("window.dispatchEvent(new CustomEvent('nativeSpeechFinished', { detail: { id: "
                + encodedId + ", status: " + encodedStatus + " } }));");
    }
}
