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
import java.util.Arrays;

public class ZipformerViEngineManager {
    private static final String TAG = "ZipformerViEngineManager";
    private static volatile OfflineRecognizer recognizer = null;
    private static OfflineRecognizer appointmentRecognizer;
    private static OfflineRecognizer marketRecognizer;
    private static OfflineModelConfig modelConfig;
    public static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo Zipformer Tiếng Việt ASR";

    public static synchronized void init(final Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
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
                ZipformerViEngineManager.modelConfig = modelConfig;
                isInitialized = true;
                statusMessage = "Zipformer Tiếng Việt ASR đã sẵn sàng";
                Log.i(TAG, "[✓] Zipformer Tiếng Việt ASR khởi tạo thành công 100%!");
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

    public static synchronized String transcribeWavBase64(Context context, String base64Wav) {
        return transcribeWavBase64(context, base64Wav, false);
    }

    static synchronized String transcribeWavBase64(Context context, String base64Wav, boolean splitAtPause) {
        return transcribeWavBase64(context, base64Wav, splitAtPause, recognizer);
    }

    static synchronized String transcribeAppointmentWav(Context context, String base64Wav) {
        if (!isReady()) return "";
        if (appointmentRecognizer == null) {
            try {
                appointmentRecognizer = makeContextRecognizer(context, "appointment-hotwords",
                        "appointment-hotwords-v2", 4, 4.0f);
            } catch (Throwable error) {
                Log.w(TAG, "Không thể nạp bộ nhận dạng lại thời gian và địa danh", error);
                return "";
            }
        }
        return transcribeWavBase64(context, base64Wav, false, appointmentRecognizer);
    }

    static synchronized String transcribeMarketWav(Context context, String base64Wav) {
        if (!isReady()) return "";
        if (marketRecognizer == null) {
            try {
                marketRecognizer = makeContextRecognizer(context, "market-hotwords",
                        "market-hotwords-v1", 8, 1.5f);
            } catch (Throwable error) {
                Log.w(TAG, "Không thể nạp bộ nhận dạng lại từ mua bán", error);
                return "";
            }
        }
        return transcribeWavBase64(context, base64Wav, false, marketRecognizer);
    }

    private static OfflineRecognizer makeContextRecognizer(Context context, String assetName,
                                                           String cachedName, int paths,
                                                           float score) throws Exception {
        File directory = new File(context.getFilesDir(), "zipformer_vi");
        File bpe = new File(directory, "appointment-bpe.vocab");
        File terms = new File(directory, cachedName + ".txt");
        copyAssetIfNeeded(context, "zipformer_vi/appointment-bpe.vocab", bpe, 1000L);
        copyAssetIfNeeded(context, "zipformer_vi/" + assetName + ".txt", terms, 1L);
        modelConfig.setModelingUnit("bpe");
        modelConfig.setBpeVocab(bpe.getAbsolutePath());
        OfflineRecognizerConfig config = new OfflineRecognizerConfig();
        config.setModelConfig(modelConfig);
        config.setDecodingMethod("modified_beam_search");
        config.setMaxActivePaths(paths);
        config.setHotwordsFile(terms.getAbsolutePath());
        config.setHotwordsScore(score);
        return new OfflineRecognizer(null, config);
    }

    private static String transcribeWavBase64(Context context, String base64Wav, boolean splitAtPause,
                                             OfflineRecognizer decoder) {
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
        if (decoder == null) decoder = recognizer;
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

            int sampleRate = waveData.getSampleRate();
            float[] samples = DigitalSilence.trimForVietnamese(waveData.getSamples(), sampleRate);
            if (splitAtPause) {
                int split = longestInteriorPause(samples, sampleRate);
                if (split < 0) return "";
                String first = decode(decoder, Arrays.copyOfRange(samples, 0, split), sampleRate);
                String second = decode(decoder, Arrays.copyOfRange(samples, split, samples.length), sampleRate);
                return first.isEmpty() || second.isEmpty() ? "" : first + ". " + second + ".";
            }
            String text = decode(decoder, samples, sampleRate);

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

    private static String decode(OfflineRecognizer decoder, float[] samples, int sampleRate) {
        OfflineStream stream = decoder.createStream("");
        try {
            stream.acceptWaveform(samples, sampleRate);
            decoder.decode(stream);
            OfflineRecognizerResult result = decoder.getResult(stream);
            String out = result != null && result.getText() != null ? result.getText().trim() : "";
            return out.replaceAll("[\\p{P}\\p{S}\\s]+", "").isEmpty() ? "" : out;
        } finally {
            stream.release();
        }
    }

    static int longestInteriorPause(float[] samples, int sampleRate) {
        if (sampleRate < 100 || samples.length > 20L * sampleRate) return -1;
        int block = sampleRate / 100;
        int count = samples.length / block;
        if (count < 124) return -1;
        double[] rms = new double[count];
        for (int frame = 0; frame < count; frame++) {
            double power = 0;
            for (int i = frame * block; i < (frame + 1) * block; i++) {
                power += samples[i] * samples[i];
            }
            rms[frame] = Math.sqrt(power / block);
        }
        double[] sorted = rms.clone();
        Arrays.sort(sorted);
        double threshold = Math.max(0.0005, sorted[(int) (0.9 * (count - 1))] * 0.03);
        int bestLength = 3;
        int midpoint = -1;
        for (int start = 0, end = 0; start < count; start = Math.max(start + 1, end)) {
            if (rms[start] >= threshold) continue;
            end = start + 1;
            while (end < count && rms[end] < threshold) end++;
            if (start >= 60 && end <= count - 60 && end - start > bestLength) {
                bestLength = end - start;
                midpoint = (start + end) * block / 2;
            }
        }
        return midpoint;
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

