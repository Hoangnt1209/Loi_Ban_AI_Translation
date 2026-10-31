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

public class MainActivity extends BridgeActivity implements TextToSpeech.OnInitListener {

    private static final String TAG = "MainActivity";
    private SpeechRecognizer speechRecognizer;
    private TextToSpeech tts;
    private MediaPlayer mediaPlayer;
    private boolean ttsReady = false;
    private volatile String activeSpeechId;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // 1. Đồng bộ màu nền WebView với splash chính thức, tránh nháy màu khi mở app.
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

        // 2. Lắng nghe sự kiện WebView
        getBridge().addWebViewListener(new com.getcapacitor.WebViewListener() {
            @Override
            public void onPageStarted(WebView v) {
                Log.i(TAG, "[WebView] Bắt đầu nạp trang: " + (v != null ? v.getUrl() : "null"));
            }
            @Override
            public void onPageLoaded(WebView v) {
                Log.i(TAG, "[✓] [WebView] Nạp trang thành công: " + (v != null ? v.getUrl() : "null"));
            }
            @Override
            public void onReceivedError(WebView v) {
                Log.e(TAG, "[!] [WebView] Lỗi tải URL: " + (v != null ? v.getUrl() : "null"));
            }
        });

        // 3. Khởi tạo Android Native TextToSpeech Engine
        try {
            tts = new TextToSpeech(this, this);
        } catch (Exception e) {
            Log.e(TAG, "[!] Lỗi khởi tạo TextToSpeech: " + e.getMessage());
        }

        // 4. Chỉ xin quyền ghi âm microphone (KHÔNG nhảy activity xin ALL_FILES)
        checkAndRequestAudioPermission();

        // 5. Trì hoãn nạp 4 AI Engine 1.5s để WebView tải xong index.html và bundle.js không bị nghẽn I/O
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
            new Thread(() -> {
                Log.i(TAG, "[*] Bắt đầu khởi động tuần tự 4 AI Engine ngoại tuyến...");
                try {
                    // Pipeline Edge AI: Zipformer (ASR) -> Llama Qwen (LLM) -> VITS Piper (TTS)
                    // Engine 1: Streaming Zipformer ASR Chữ Mông VN (Sherpa-ONNX)
                    ZipformerEngineManager.init(MainActivity.this);
                    Thread.sleep(200);
                    // Engine 2: Zipformer ASR Tiếng Việt (Sherpa-ONNX 30M INT8)
                    ZipformerViEngineManager.init(MainActivity.this);
                    Thread.sleep(200);
                    // Engine 3: VITS Piper Voice (Sherpa-ONNX 22.05kHz)
                    VitsPiperEngineManager.init(MainActivity.this);
                    Thread.sleep(300);
                    // Engine 4: Llama GGUF Server (Qwen2.5-1.5B MôngLink)
                    LlamaEngineManager.initAndStart(MainActivity.this);
                } catch (Exception ex) {
                    Log.e(TAG, "[!] Lỗi nạp AI Engine: " + ex.getMessage());
                }
            }).start();
        }, 1500);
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
                @Override public void onError(String utteranceId) { completeNativeSpeech(utteranceId); }
                @Override public void onStop(String utteranceId, boolean interrupted) { completeNativeSpeech(utteranceId); }
            });
            Log.i(TAG, "[✓] Native TextToSpeech đã sẵn sàng!");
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
        ZipformerEngineManager.stop();
        LlamaEngineManager.stop();
        VitsPiperEngineManager.stop();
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

    // Không cần xin quyền bộ nhớ (Storage) vì toàn bộ model và audio nằm trong APK và bộ nhớ private của app.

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
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false);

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
                @Override public void onPartialResults(Bundle partialResults) {}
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
            return (ZipformerEngineManager.isReady() || ZipformerViEngineManager.isReady()) && 
                   VitsPiperEngineManager.isReady() && 
                   LlamaEngineManager.isRunning;
        }

        @JavascriptInterface
        public String getAiOverallStatus() {
            if (!ZipformerEngineManager.isInitialized) {
                return ZipformerEngineManager.statusMessage;
            }
            if (!ZipformerViEngineManager.isInitialized) {
                return ZipformerViEngineManager.statusMessage;
            }
            if (!VitsPiperEngineManager.isReady()) {
                return VitsPiperEngineManager.statusMessage;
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
        public String transcribeHmongWav(String base64Wav) {
            // Streaming Zipformer ASR Chữ Mông Việt Nam (Sherpa-ONNX, RTF 0.015, ~0.05s)
            if (ZipformerEngineManager.isReady()) {
                String text = ZipformerEngineManager.transcribeWavBase64(MainActivity.this, base64Wav);
                if (text != null && !text.isEmpty()) {
                    return text;
                }
            }
            return "";
        }

        @JavascriptInterface
        public String transcribeViWav(String base64Wav) {
            // Zipformer Tiếng Việt (Sherpa-ONNX 30M, siêu nhẹ ~33MB, siêu nhanh ~0.05s)
            if (ZipformerViEngineManager.isReady()) {
                String text = ZipformerViEngineManager.transcribeWavBase64(MainActivity.this, base64Wav);
                if (text != null && !text.isEmpty()) {
                    return text;
                }
            }
            return "";
        }

        @JavascriptInterface
        public boolean speakNative(String text, String lang, float rate, float pitch, String playbackId) {
            stopSpeaking();
            activeSpeechId = playbackId;
            boolean isVietnamese = "vi".equalsIgnoreCase(lang) || "vi-VN".equalsIgnoreCase(lang);
            float effectiveRate = (rate > 0) ? rate : 1.0f;

            // 1. ƯU TIÊN SỐ 1: VITS Piper ONNX Engine (Giọng Nam Điềm Đạm - Model #4)
            // - Với Tiếng Việt: Đọc văn bản thuần túy chuẩn xác 100%, trầm ấm, điềm đạm
            // - Với Tiếng Mông: Đọc văn bản đã chuyển âm chuẩn tiếng bồi 1.15x
            boolean vitsSuccess = VitsPiperEngineManager.speakPhonetic(
                    MainActivity.this, text, effectiveRate, () -> completeNativeSpeech(playbackId));
            if (vitsSuccess) {
                Log.i(TAG, "[✓] Đã phát bằng VITS Piper Nam Điềm Đạm (" + (isVietnamese ? "Tiếng Việt" : "Tiếng Mông") + ") thành công: " + text);
                return true;
            }

            // 2. FALLBACK: Dùng Android Native TextToSpeech nếu VITS chưa sẵn sàng hoặc bận
            if (tts == null || !ttsReady) {
                completeNativeSpeech(playbackId);
                return false;
            }
            runOnUiThread(() -> {
                if (tts != null && ttsReady) {
                    try {
                        tts.setSpeechRate(effectiveRate);
                        tts.setPitch(pitch > 0 ? pitch : 1.0f);
                        int speakResult = tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, playbackId);
                        if (speakResult == TextToSpeech.ERROR) completeNativeSpeech(playbackId);
                        Log.i(TAG, "[*] Fallback Native TextToSpeech (" + (isVietnamese ? "Tiếng Việt" : "Tiếng Mông") + "): " + text);
                    } catch (Exception e) {
                        Log.e(TAG, "[!] Lỗi speakNative Native TTS: " + e.getMessage());
                        completeNativeSpeech(playbackId);
                    }
                } else {
                    Log.w(TAG, "[!] Cả VITS và Native TTS đều chưa sẵn sàng!");
                    completeNativeSpeech(playbackId);
                }
            });
            return true;
        }

        @JavascriptInterface
        public void stopSpeaking() {
            String stoppedId = activeSpeechId;
            activeSpeechId = null;
            VitsPiperEngineManager.stop();
            runOnUiThread(() -> {
                if (tts != null) {
                    tts.stop();
                }
                if (mediaPlayer != null && mediaPlayer.isPlaying()) {
                    mediaPlayer.stop();
                }
            });
            if (stoppedId != null) dispatchNativeSpeechFinished(stoppedId);
        }

        @JavascriptInterface
        public boolean playNativeAudioFile(String relativePath, String playbackId) {
            try {
                String stoppedId = activeSpeechId;
                activeSpeechId = null;
                VitsPiperEngineManager.stop();
                runOnUiThread(() -> {
                    if (tts != null) tts.stop();
                });
                if (stoppedId != null) dispatchNativeSpeechFinished(stoppedId);
                activeSpeechId = playbackId;
                String cleanPath = relativePath.startsWith("/") ? relativePath.substring(1) : relativePath;
                String assetPath = cleanPath.startsWith("public/") ? cleanPath : "public/" + cleanPath;
                AssetFileDescriptor afd = getAssets().openFd(assetPath);
                if (mediaPlayer != null) {
                    try {
                        mediaPlayer.reset();
                    } catch (Exception ignored) {}
                } else {
                    mediaPlayer = new MediaPlayer();
                }
                mediaPlayer.setAudioAttributes(new AudioAttributes.Builder()
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .setUsage(AudioAttributes.USAGE_ASSISTANCE_ACCESSIBILITY)
                        .build());
                mediaPlayer.setDataSource(afd.getFileDescriptor(), afd.getStartOffset(), afd.getLength());
                afd.close();
                mediaPlayer.setOnCompletionListener(player -> completeNativeSpeech(playbackId));
                mediaPlayer.setOnErrorListener((player, what, extra) -> {
                    completeNativeSpeech(playbackId);
                    return true;
                });
                mediaPlayer.prepare();
                mediaPlayer.start();
                Log.i(TAG, "[✓] Đang phát audio gốc bản địa từ assets: " + assetPath);
                return true;
            } catch (Exception e) {
                Log.w(TAG, "[!] Không thể phát file âm thanh: " + relativePath + ": " + e.getMessage());
                if (playbackId.equals(activeSpeechId)) activeSpeechId = null;
                return false;
            }
        }
    }

    private void completeNativeSpeech(String playbackId) {
        if (playbackId == null || !playbackId.equals(activeSpeechId)) return;
        activeSpeechId = null;
        dispatchNativeSpeechFinished(playbackId);
    }

    private void dispatchNativeSpeechFinished(String playbackId) {
        String encodedId = JSONObject.quote(playbackId);
        sendToWeb("window.dispatchEvent(new CustomEvent('nativeSpeechFinished', { detail: { id: " + encodedId + " } }));");
    }
}
