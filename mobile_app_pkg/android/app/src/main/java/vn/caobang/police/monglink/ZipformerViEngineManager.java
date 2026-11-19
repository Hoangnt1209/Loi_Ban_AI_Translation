package vn.caobang.police.monglink;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import com.k2fsa.sherpa.onnx.OfflineModelConfig;
import com.k2fsa.sherpa.onnx.OfflineRecognizer;
import com.k2fsa.sherpa.onnx.OfflineRecognizerConfig;
import com.k2fsa.sherpa.onnx.OfflineRecognizerResult;
import com.k2fsa.sherpa.onnx.OfflineStream;
import com.k2fsa.sherpa.onnx.OfflineTransducerModelConfig;
import com.k2fsa.sherpa.onnx.WaveData;
import com.k2fsa.sherpa.onnx.WaveReader;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

public class ZipformerViEngineManager {
    private static final String TAG = "ZipformerViEngineManager";
    private static volatile OfflineRecognizer recognizer = null;
    public static volatile boolean isInitialized = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo Zipformer Tiếng Việt ASR";

    public static synchronized void init(final Context context) {
        if (isInitialized) return;
        statusMessage = "Đang khởi tạo Zipformer Tiếng Việt ASR...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Bắt đầu khởi tạo Offline Zipformer Tiếng Việt (Sherpa-ONNX 30M INT8)...");

                File zipformerViDir = new File(context.getFilesDir(), "zipformer_vi");
                if (!zipformerViDir.exists()) {
                    zipformerViDir.mkdirs();
                }

                File encoderFile = new File(zipformerViDir, "encoder.int8.onnx");
                File decoderFile = new File(zipformerViDir, "decoder.onnx");
                File joinerFile = new File(zipformerViDir, "joiner.int8.onnx");
                File tokensFile = new File(zipformerViDir, "tokens.txt");

                copyAssetIfNeeded(context, "zipformer_vi/encoder.int8.onnx", encoderFile, 20000000L);
                copyAssetIfNeeded(context, "zipformer_vi/decoder.onnx", decoderFile, 4000000L);
                copyAssetIfNeeded(context, "zipformer_vi/joiner.int8.onnx", joinerFile, 800000L);
                copyAssetIfNeeded(context, "zipformer_vi/tokens.txt", tokensFile, 15000L);

                OfflineTransducerModelConfig transducerConfig = new OfflineTransducerModelConfig();
                transducerConfig.setEncoder(encoderFile.getAbsolutePath());
                transducerConfig.setDecoder(decoderFile.getAbsolutePath());
                transducerConfig.setJoiner(joinerFile.getAbsolutePath());

                OfflineModelConfig modelConfig = new OfflineModelConfig();
                modelConfig.setTransducer(transducerConfig);
                modelConfig.setTokens(tokensFile.getAbsolutePath());
                modelConfig.setNumThreads(2);
                modelConfig.setProvider("cpu");

                OfflineRecognizerConfig config = new OfflineRecognizerConfig();
                config.setModelConfig(modelConfig);
                config.setDecodingMethod("greedy_search");

                recognizer = new OfflineRecognizer(null, config);
                isInitialized = true;
                statusMessage = "Zipformer Tiếng Việt ASR đã sẵn sàng";
                Log.i(TAG, "[✓] Zipformer Tiếng Việt ASR khởi tạo thành công 100%!");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp Zipformer Tiếng Việt: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi khởi tạo Zipformer Tiếng Việt: " + e.getMessage(), e);
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && recognizer != null;
    }

    public static synchronized String transcribeWavBase64(Context context, String base64Wav) {
        if (!isReady() && !isInitialized) {
            Log.i(TAG, "[*] Zipformer Tiếng Việt đang nạp, chờ tối đa 5 giây...");
            long start = System.currentTimeMillis();
            while (!isReady() && !isInitialized && (System.currentTimeMillis() - start < 5000)) {
                try {
                    Thread.sleep(100);
                } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady()) {
            Log.w(TAG, "[!] Zipformer Tiếng Việt chưa sẵn sàng!");
            return "";
        }
        File tempWav = null;
        try {
            byte[] wavBytes = Base64.decode(base64Wav, Base64.DEFAULT);
            File cacheDir = new File(context.getCacheDir(), "audio");
            if (!cacheDir.exists()) {
                cacheDir.mkdirs();
            }
            tempWav = new File(cacheDir, "zipformer_vi_in.wav");
            FileOutputStream fos = new FileOutputStream(tempWav);
            fos.write(wavBytes);
            fos.flush();
            fos.close();

            WaveData waveData = WaveReader.Companion.readWaveFromFile(tempWav.getAbsolutePath());
            if (waveData == null || waveData.getSamples() == null || waveData.getSamples().length == 0) {
                Log.w(TAG, "[!] Không đọc được mẫu âm thanh WAV (Tiếng Việt)");
                return "";
            }

            OfflineStream stream = recognizer.createStream("");
            stream.acceptWaveform(waveData.getSamples(), waveData.getSampleRate());
            recognizer.decode(stream);

            OfflineRecognizerResult result = recognizer.getResult(stream);
            String text = (result != null && result.getText() != null) ? result.getText().trim() : "";
            stream.release();

            Log.i(TAG, "[✓] Zipformer Tiếng Việt ASR nhận diện: \"" + text + "\"");
            return text;
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi Zipformer Tiếng Việt transcribeWavBase64: " + e.getMessage(), e);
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
}

