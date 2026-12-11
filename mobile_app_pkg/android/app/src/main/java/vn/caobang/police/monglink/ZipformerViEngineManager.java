package vn.caobang.police.monglink;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import com.k2fsa.sherpa.onnx.OnlineModelConfig;
import com.k2fsa.sherpa.onnx.OnlineRecognizer;
import com.k2fsa.sherpa.onnx.OnlineRecognizerConfig;
import com.k2fsa.sherpa.onnx.OnlineRecognizerResult;
import com.k2fsa.sherpa.onnx.OnlineStream;
import com.k2fsa.sherpa.onnx.OnlineTransducerModelConfig;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

public class ZipformerViEngineManager {
    private static final String TAG = "ZipformerViEngineManager";
    private static final String STREAMING_STAMP = "zipformer_vi_streaming_6000h_c16_v4.stamp";
    private static volatile OnlineRecognizer recognizer = null;
    private static OnlineStream liveStream = null;
    public static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo Streaming Zipformer Tiếng Việt ASR";

    public static synchronized void init(final Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo Streaming Zipformer Tiếng Việt ASR...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Bắt đầu khởi tạo Streaming Zipformer Tiếng Việt (Sherpa-ONNX 30M 6000h)...");

                File zipformerViDir = new File(context.getFilesDir(), "zipformer_vi");
                if (!zipformerViDir.exists()) {
                    zipformerViDir.mkdirs();
                }

                File encoderFile = new File(zipformerViDir, "encoder.onnx");
                File decoderFile = new File(zipformerViDir, "decoder.onnx");
                File joinerFile = new File(zipformerViDir, "joiner.onnx");
                File tokensFile = new File(zipformerViDir, "tokens.txt");
                File stampFile = new File(zipformerViDir, STREAMING_STAMP);

                if (!stampFile.exists()) {
                    File[] oldFiles = zipformerViDir.listFiles();
                    if (oldFiles != null) {
                        for (File f : oldFiles) {
                            if (f.getName().endsWith(".stamp")) f.delete();
                        }
                    }
                    copyAssetAlways(context, "zipformer_vi/encoder.onnx", encoderFile);
                    copyAssetAlways(context, "zipformer_vi/decoder.onnx", decoderFile);
                    copyAssetAlways(context, "zipformer_vi/joiner.onnx", joinerFile);
                    copyAssetAlways(context, "zipformer_vi/tokens.txt", tokensFile);
                    try (FileOutputStream out = new FileOutputStream(stampFile)) {
                        out.write(STREAMING_STAMP.getBytes());
                    }
                } else {
                    copyAssetIfNeeded(context, "zipformer_vi/encoder.onnx", encoderFile, 30000000L);
                    copyAssetIfNeeded(context, "zipformer_vi/decoder.onnx", decoderFile, 1500000L);
                    copyAssetIfNeeded(context, "zipformer_vi/joiner.onnx", joinerFile, 1000000L);
                    copyAssetIfNeeded(context, "zipformer_vi/tokens.txt", tokensFile, 10000L);
                }

                OnlineTransducerModelConfig transducerConfig = new OnlineTransducerModelConfig();
                transducerConfig.setEncoder(encoderFile.getAbsolutePath());
                transducerConfig.setDecoder(decoderFile.getAbsolutePath());
                transducerConfig.setJoiner(joinerFile.getAbsolutePath());

                OnlineModelConfig modelConfig = new OnlineModelConfig();
                modelConfig.setTransducer(transducerConfig);
                modelConfig.setTokens(tokensFile.getAbsolutePath());
                modelConfig.setNumThreads(4);
                modelConfig.setProvider("cpu");

                OnlineRecognizerConfig config = new OnlineRecognizerConfig();
                config.setModelConfig(modelConfig);
                config.setDecodingMethod("greedy_search");

                recognizer = new OnlineRecognizer(null, config);
                isInitialized = true;
                statusMessage = "Streaming Zipformer Tiếng Việt ASR đã sẵn sàng";
                Log.i(TAG, "[✓] Streaming Zipformer Tiếng Việt 6000h khởi tạo thành công 100%!");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp Zipformer Tiếng Việt: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi khởi tạo Zipformer Tiếng Việt: " + e.getMessage(), e);
            } finally {
                isInitializing = false;
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && recognizer != null;
    }

    public static synchronized boolean startLiveStream() {
        if (!isReady()) return false;
        if (liveStream != null) {
            try { liveStream.release(); } catch (Throwable ignored) {}
            liveStream = null;
        }
        try {
            liveStream = recognizer.createStream("");
            if (liveStream != null) {
                // Feed 200ms leading silence (matching transcribeWavBase64 & iOS Engines.swift) so opening syllable never clips
                liveStream.acceptWaveform(new float[3200], 16000);
            }
            return liveStream != null;
        } catch (Throwable e) {
            Log.e(TAG, "[!] startLiveStream failed: " + e.getMessage(), e);
            return false;
        }
    }

    public static synchronized String feedLivePcmBase64(String base64Pcm) {
        if (!isReady() || liveStream == null || base64Pcm == null || base64Pcm.isEmpty()) return "";
        try {
            float[] samples = decodePcm16Base64(base64Pcm);
            if (samples.length == 0) return "";
            liveStream.acceptWaveform(samples, 16000);
            while (recognizer.isReady(liveStream)) {
                recognizer.decode(liveStream);
            }
            OnlineRecognizerResult res = recognizer.getResult(liveStream);
            return cleanViText(res != null ? res.getText() : "");
        } catch (Throwable e) {
            Log.w(TAG, "[!] feedLivePcmBase64 error: " + e.getMessage());
            return "";
        }
    }

    public static synchronized String finishLiveStream() {
        if (!isReady() || liveStream == null) return "";
        try {
            float[] tail = new float[8000]; // 0.5s tail silence
            liveStream.acceptWaveform(tail, 16000);
            liveStream.inputFinished();
            while (recognizer.isReady(liveStream)) {
                recognizer.decode(liveStream);
            }
            OnlineRecognizerResult res = recognizer.getResult(liveStream);
            return cleanViText(res != null ? res.getText() : "");
        } catch (Throwable e) {
            Log.w(TAG, "[!] finishLiveStream error: " + e.getMessage());
            return "";
        } finally {
            try { liveStream.release(); } catch (Throwable ignored) {}
            liveStream = null;
        }
    }

    public static synchronized void cancelLiveStream() {
        if (liveStream != null) {
            try { liveStream.release(); } catch (Throwable ignored) {}
            liveStream = null;
        }
    }

    public static synchronized String transcribeWavBase64(Context context, String base64Wav) {
        return transcribeWavBase64(context, base64Wav, false);
    }

    static synchronized String transcribeWavBase64(Context context, String base64Wav, boolean splitAtPause) {
        if (!isReady() && !isInitialized) {
            long start = System.currentTimeMillis();
            while (!isReady() && !isInitialized && (System.currentTimeMillis() - start < 15000)) {
                try { Thread.sleep(100); } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady() || base64Wav == null || base64Wav.isEmpty()) return "";

        OnlineStream stream = null;
        try {
            byte[] wavBytes = Base64.decode(base64Wav, Base64.DEFAULT);
            if (wavBytes.length <= 44) return "";
            int sr = ByteBuffer.wrap(wavBytes, 24, 4).order(ByteOrder.LITTLE_ENDIAN).getInt();
            if (sr <= 0) sr = 16000;
            int n = (wavBytes.length - 44) / 2;
            float[] samples = new float[n];
            ByteBuffer bb = ByteBuffer.wrap(wavBytes, 44, n * 2).order(ByteOrder.LITTLE_ENDIAN);
            for (int i = 0; i < n; i++) samples[i] = bb.getShort() / 32768.0f;
            stream = recognizer.createStream("");
            float[] lead = new float[3200];
            float[] tail = new float[9600];
            stream.acceptWaveform(lead, sr);
            stream.acceptWaveform(samples, sr);
            stream.acceptWaveform(tail, sr);
            stream.inputFinished();
            while (recognizer.isReady(stream)) {
                recognizer.decode(stream);
            }
            OnlineRecognizerResult res = recognizer.getResult(stream);
            String text = cleanViText(res != null ? res.getText() : "");
            Log.i(TAG, "[✓] Streaming VI ASR kết quả: \"" + text + "\"");
            return text;
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi nhận diện giọng Việt: " + e.getMessage(), e);
            return "";
        } finally {
            if (stream != null) {
                try { stream.release(); } catch (Throwable ignored) {}
            }
        }
    }

    static synchronized String transcribeAppointmentWav(Context context, String base64Wav) {
        return transcribeWavBase64(context, base64Wav, false);
    }

    static synchronized String transcribeMarketWav(Context context, String base64Wav) {
        return transcribeWavBase64(context, base64Wav, false);
    }

    private static float[] decodePcm16Base64(String base64Pcm) {
        byte[] bytes = Base64.decode(base64Pcm, Base64.DEFAULT);
        int n = bytes.length / 2;
        float[] samples = new float[n];
        ByteBuffer bb = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);
        for (int i = 0; i < n; i++) {
            samples[i] = bb.getShort() / 32768.0f;
        }
        return samples;
    }

    private static String cleanViText(String raw) {
        if (raw == null) return "";
        String t = raw.replace("<", "").replace(">", "").replaceAll("\\s+", " ").trim();
        return t;
    }

    private static void copyAssetIfNeeded(Context context, String assetPath, File destFile, long minBytes) throws Exception {
        if (destFile.exists() && destFile.length() >= minBytes) return;
        copyAssetAlways(context, assetPath, destFile);
    }

    private static void copyAssetAlways(Context context, String assetPath, File destFile) throws Exception {
        boolean stripCr = assetPath.endsWith(".txt");
        try (InputStream is = context.getAssets().open(assetPath);
             FileOutputStream fos = new FileOutputStream(destFile)) {
            byte[] buffer = new byte[65536];
            int read;
            while ((read = is.read(buffer)) != -1) {
                if (stripCr) {
                    for (int i = 0; i < read; i++) {
                        if (buffer[i] != '\r') fos.write(buffer[i]);
                    }
                } else {
                    fos.write(buffer, 0, read);
                }
            }
            fos.flush();
        }
    }
}
