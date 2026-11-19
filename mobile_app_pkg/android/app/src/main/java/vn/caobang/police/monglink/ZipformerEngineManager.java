package vn.caobang.police.monglink;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import com.k2fsa.sherpa.onnx.OnlineModelConfig;
import com.k2fsa.sherpa.onnx.OnlineRecognizer;
import com.k2fsa.sherpa.onnx.OnlineRecognizerConfig;
import com.k2fsa.sherpa.onnx.OnlineStream;
import com.k2fsa.sherpa.onnx.OnlineTransducerModelConfig;
import com.k2fsa.sherpa.onnx.WaveData;
import com.k2fsa.sherpa.onnx.WaveReader;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

public class ZipformerEngineManager {
    private static final String TAG = "ZipformerEngineManager";
    private static volatile OnlineRecognizer recognizer = null;
    public static volatile boolean isInitialized = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo Streaming Zipformer ASR";

    public static synchronized void init(final Context context) {
        if (isInitialized) return;
        statusMessage = "Đang khởi tạo Streaming Zipformer ASR...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Bắt đầu khởi tạo Streaming Zipformer ASR (Sherpa-ONNX)...");

                File zipformerDir = new File(context.getFilesDir(), "zipformer");
                if (!zipformerDir.exists()) {
                    zipformerDir.mkdirs();
                }

                File encoderFile = new File(zipformerDir, "encoder.int8.onnx");
                File decoderFile = new File(zipformerDir, "decoder.int8.onnx");
                File joinerFile = new File(zipformerDir, "joiner.int8.onnx");
                File tokensFile = new File(zipformerDir, "tokens.txt");

                copyAssetIfNeeded(context, "zipformer/encoder.int8.onnx", encoderFile, 50000000L);
                copyAssetIfNeeded(context, "zipformer/decoder.int8.onnx", decoderFile, 200000L);
                copyAssetIfNeeded(context, "zipformer/joiner.int8.onnx", joinerFile, 100000L);
                copyAssetIfNeeded(context, "zipformer/tokens.txt", tokensFile, 1000L);

                OnlineTransducerModelConfig transducerConfig = new OnlineTransducerModelConfig();
                transducerConfig.setEncoder(encoderFile.getAbsolutePath());
                transducerConfig.setDecoder(decoderFile.getAbsolutePath());
                transducerConfig.setJoiner(joinerFile.getAbsolutePath());

                OnlineModelConfig modelConfig = new OnlineModelConfig();
                modelConfig.setTransducer(transducerConfig);
                modelConfig.setTokens(tokensFile.getAbsolutePath());
                modelConfig.setNumThreads(2);
                modelConfig.setProvider("cpu");

                OnlineRecognizerConfig config = new OnlineRecognizerConfig();
                config.setModelConfig(modelConfig);
                config.setDecodingMethod("greedy_search");

                recognizer = new OnlineRecognizer(null, config);
                isInitialized = true;
                statusMessage = "Streaming Zipformer ASR đã sẵn sàng";
                Log.i(TAG, "[✓] Streaming Zipformer ASR khởi tạo thành công 100%!");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp Zipformer ASR: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi khởi tạo Zipformer ASR: " + e.getMessage(), e);
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && recognizer != null;
    }

    public static synchronized String transcribeWavBase64(Context context, String base64Wav) {
        if (!isReady() && !isInitialized) {
            Log.i(TAG, "[*] Zipformer ASR đang nạp, chờ tối đa 5 giây...");
            long start = System.currentTimeMillis();
            while (!isReady() && !isInitialized && (System.currentTimeMillis() - start < 5000)) {
                try {
                    Thread.sleep(100);
                } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady()) {
            Log.w(TAG, "[!] Zipformer ASR chưa sẵn sàng!");
            return "";
        }
        File tempWav = null;
        try {
            byte[] wavBytes = Base64.decode(base64Wav, Base64.DEFAULT);
            File cacheDir = new File(context.getCacheDir(), "audio");
            if (!cacheDir.exists()) {
                cacheDir.mkdirs();
            }
            tempWav = new File(cacheDir, "zipformer_in.wav");
            FileOutputStream fos = new FileOutputStream(tempWav);
            fos.write(wavBytes);
            fos.flush();
            fos.close();

            WaveData waveData = WaveReader.Companion.readWaveFromFile(tempWav.getAbsolutePath());
            if (waveData == null || waveData.getSamples() == null || waveData.getSamples().length == 0) {
                Log.w(TAG, "[!] Không đọc được mẫu âm thanh WAV");
                return "";
            }

            OnlineStream stream = recognizer.createStream("");
            stream.acceptWaveform(waveData.getSamples(), waveData.getSampleRate());
            stream.inputFinished();

            while (recognizer.isReady(stream)) {
                recognizer.decode(stream);
            }

            String text = recognizer.getResult(stream).getText();
            stream.release();

            Log.i(TAG, "[✓] Zipformer ASR nhận diện kết quả: \"" + text + "\"");
            return (text != null) ? text.trim() : "";
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi Zipformer transcribeWavBase64: " + e.getMessage(), e);
            return "";
        } finally {
            if (tempWav != null && tempWav.exists()) {
                tempWav.delete();
            }
        }
    }

    private static void copyAssetIfNeeded(Context context, String assetPath, File destFile, long minSize) throws Exception {
        if (destFile.exists() && destFile.length() >= minSize) {
            return;
        }
        if (destFile.exists()) {
            destFile.delete();
        }
        File tempFile = new File(destFile.getAbsolutePath() + ".tmp");
        if (tempFile.exists()) tempFile.delete();

        InputStream is = context.getAssets().open(assetPath);
        FileOutputStream fos = new FileOutputStream(tempFile);
        byte[] buffer = new byte[65536];
        int read;
        while ((read = is.read(buffer)) != -1) {
            fos.write(buffer, 0, read);
        }
        fos.flush();
        fos.close();
        is.close();

        if (tempFile.exists() && tempFile.length() >= minSize) {
            tempFile.renameTo(destFile);
        } else {
            tempFile.delete();
            throw new IllegalStateException("Lỗi trích xuất asset: " + assetPath);
        }
    }

    public static synchronized void stop() {
        if (recognizer != null) {
            try {
                recognizer.release();
            } catch (Exception ignored) {}
            recognizer = null;
            isInitialized = false;
        }
    }
}
