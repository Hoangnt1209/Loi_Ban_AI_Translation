package vn.caobang.police.monglink;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.util.Log;

import com.k2fsa.sherpa.onnx.GeneratedAudio;
import com.k2fsa.sherpa.onnx.OfflineTts;
import com.k2fsa.sherpa.onnx.OfflineTtsConfig;
import com.k2fsa.sherpa.onnx.OfflineTtsModelConfig;
import com.k2fsa.sherpa.onnx.OfflineTtsVitsModelConfig;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

public class VitsPiperEngineManager {
    private static final String TAG = "VitsPiperEngineManager";
    private static volatile OfflineTts vitsTts = null;
    private static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile String statusMessage = "Chưa khởi tạo giọng đọc ngoại tuyến";
    public static volatile boolean hasError = false;
    private static MediaPlayer mediaPlayer = null;

    public static synchronized void init(Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo giọng đọc ngoại tuyến...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Đang khởi tạo VITS Piper Voice Clone ONNX Engine (Model #4)...");

                File vitsDir = new File(context.getFilesDir(), "vits");
                if (!vitsDir.exists()) {
                    vitsDir.mkdirs();
                }

                File modelFile = new File(vitsDir, "model.onnx");
                File tokensFile = new File(vitsDir, "tokens.txt");
                File espeakDir = new File(vitsDir, "espeak-ng-data");

                // 1. Trích xuất model.onnx (~63.5 MB)
                final long MIN_VITS_SIZE = 60000000L;
                if (modelFile.exists() && modelFile.length() < MIN_VITS_SIZE) {
                    Log.w(TAG, "[!] VITS model.onnx lỗi kích thước (" + modelFile.length() + " bytes). Đang xóa để giải nén lại...");
                    modelFile.delete();
                }
                if (!modelFile.exists()) {
                    Log.i(TAG, "[*] Trích xuất VITS Piper model.onnx (~63MB)...");
                    File tempVits = new File(vitsDir, "model.onnx.tmp");
                    copyAssetToFile(context, "vits/model.onnx", tempVits);
                    if (tempVits.exists() && tempVits.length() >= MIN_VITS_SIZE) {
                        tempVits.renameTo(modelFile);
                        Log.i(TAG, "[✓] Trích xuất VITS model.onnx hoàn tất!");
                    } else {
                        tempVits.delete();
                        throw new IllegalStateException("Trích xuất VITS model.onnx không đạt kích thước");
                    }
                }

                // 2. Trích xuất tokens.txt
                if (!tokensFile.exists() || tokensFile.length() == 0) {
                    copyAssetToFile(context, "vits/tokens.txt", tokensFile);
                }

                // 3. Trích xuất thư mục espeak-ng-data (~9MB)
                if (!espeakDir.exists() || !new File(espeakDir, "phontab").exists()) {
                    Log.i(TAG, "[*] Trích xuất espeak-ng-data...");
                    copyAssetFolder(context, "vits/espeak-ng-data", espeakDir);
                }

                OfflineTtsVitsModelConfig vitsConfig = new OfflineTtsVitsModelConfig();
                vitsConfig.setModel(modelFile.getAbsolutePath());
                vitsConfig.setTokens(tokensFile.getAbsolutePath());
                vitsConfig.setDataDir(espeakDir.getAbsolutePath());
                vitsConfig.setNoiseScale(0.4f);
                vitsConfig.setNoiseScaleW(0.6f);
                vitsConfig.setLengthScale(1.0f);

                OfflineTtsModelConfig modelConfig = new OfflineTtsModelConfig();
                modelConfig.setVits(vitsConfig);
                modelConfig.setNumThreads(2);
                modelConfig.setProvider("cpu");

                OfflineTtsConfig config = new OfflineTtsConfig();
                config.setModel(modelConfig);

                vitsTts = new OfflineTts(null, config);
                isInitialized = true;
                statusMessage = "Giọng đọc ngoại tuyến đã sẵn sàng";
                Log.i(TAG, "[✓] VITS Piper Voice Clone ONNX Engine đã sẵn sàng! Tần số mẫu: " + vitsTts.sampleRate() + "Hz");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp giọng đọc: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi nạp VITS Piper Voice Clone: " + e.getMessage(), e);
            } finally {
                isInitializing = false;
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && vitsTts != null;
    }

    public static synchronized boolean speakPhonetic(Context context, String text, float rate, Runnable onComplete) {
        if (!isReady() && isInitializing) {
            Log.i(TAG, "[*] VITS Piper đang trong quá trình nạp, chờ tối đa 5 giây...");
            long start = System.currentTimeMillis();
            while (!isReady() && isInitializing && (System.currentTimeMillis() - start < 5000)) {
                try {
                    Thread.sleep(100);
                } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady()) {
            Log.w(TAG, "[!] VITS Piper chưa sẵn sàng!");
            return false;
        }
        try {
            float speed = (rate > 0) ? rate : 1.0f;
            Log.i(TAG, "[*] VITS Piper đang tổng hợp giọng nơ-ron: \"" + text + "\"");
            GeneratedAudio audio = vitsTts.generate(text, 0, speed);
            if (audio == null || audio.getSamples() == null || audio.getSamples().length == 0) {
                Log.w(TAG, "[!] VITS Piper không sinh được audio cho: " + text);
                return false;
            }

            File wavOut = new File(context.getCacheDir(), "vits_piper_out.wav");
            audio.save(wavOut.getAbsolutePath());

            return playWavFile(wavOut, onComplete);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi speakPhonetic: " + e.getMessage(), e);
            return false;
        }
    }

    private static synchronized boolean playWavFile(File wavFile, Runnable onComplete) {
        try {
            if (mediaPlayer != null) {
                try { mediaPlayer.reset(); } catch (Exception ignored) {}
            } else {
                mediaPlayer = new MediaPlayer();
            }
            mediaPlayer.setAudioAttributes(new AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .build());
            mediaPlayer.setDataSource(wavFile.getAbsolutePath());
            mediaPlayer.setVolume(1.0f, 1.0f);
            mediaPlayer.setOnCompletionListener(player -> {
                if (onComplete != null) onComplete.run();
            });
            mediaPlayer.setOnErrorListener((player, what, extra) -> {
                if (onComplete != null) onComplete.run();
                return true;
            });
            mediaPlayer.prepare();
            mediaPlayer.start();
            Log.i(TAG, "[✓] Đang phát VITS Piper Voice Clone qua loa ngoài thành công!");
            return true;
        } catch (Exception e) {
            Log.e(TAG, "[!] Lỗi phát audio VITS qua MediaPlayer: " + e.getMessage(), e);
            return false;
        }
    }

    public static synchronized void stop() {
        if (mediaPlayer != null) {
            try {
                if (mediaPlayer.isPlaying()) mediaPlayer.stop();
                mediaPlayer.reset();
            } catch (Exception ignored) {}
        }
    }

    private static void copyAssetToFile(Context context, String assetPath, File destFile) throws Exception {
        InputStream is = context.getAssets().open(assetPath);
        FileOutputStream fos = new FileOutputStream(destFile);
        byte[] buffer = new byte[65536];
        int read;
        while ((read = is.read(buffer)) != -1) {
            fos.write(buffer, 0, read);
        }
        fos.flush();
        fos.close();
        is.close();
    }

    private static void copyAssetFolder(Context context, String assetFolder, File destDir) {
        try {
            String[] files = context.getAssets().list(assetFolder);
            if (files == null || files.length == 0) return;
            if (!destDir.exists()) destDir.mkdirs();

            for (String file : files) {
                String subAsset = assetFolder + "/" + file;
                File subDest = new File(destDir, file);
                String[] subFiles = context.getAssets().list(subAsset);
                if (subFiles != null && subFiles.length > 0) {
                    copyAssetFolder(context, subAsset, subDest);
                } else {
                    copyAssetToFile(context, subAsset, subDest);
                }
            }
        } catch (Exception e) {
            Log.w(TAG, "[!] Lỗi copy folder asset " + assetFolder + ": " + e.getMessage());
        }
    }

}
