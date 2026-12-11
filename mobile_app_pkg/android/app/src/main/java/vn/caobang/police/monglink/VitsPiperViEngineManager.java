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
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class VitsPiperViEngineManager {
    private static final String TAG = "VitsPiperViEngineManager";
    private static final String ASSET_VERSION_STAMP = "vits_vi_diemdam_v1.stamp";
    private static volatile OfflineTts vitsVi = null;
    private static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo giọng Nam Tiếng Việt";
    private static MediaPlayer mediaPlayer = null;
    private static final Object SYNTH_LOCK = new Object();
    private static final ExecutorService PRE_SYNTH_EXECUTOR = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "MongLink-VitsViPreSynth");
        t.setDaemon(true);
        return t;
    });
    private static int wavSlot = 0;
    private static volatile String preSynthKey = null;
    private static volatile Future<File> preSynthFuture = null;

    public static synchronized void init(final Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo giọng Nam Tiếng Việt (Piper VITS)...";

        new Thread(() -> {
            try {
                File dir = new File(context.getFilesDir(), "vits_vi");
                if (!dir.exists()) dir.mkdirs();

                File modelFile = new File(dir, "model.onnx");
                File tokensFile = new File(dir, "tokens.txt");
                File espeakDir = new File(dir, "espeak-ng-data");
                File stampFile = new File(dir, ASSET_VERSION_STAMP);

                if (!stampFile.exists() || !modelFile.exists() || !tokensFile.exists() || !espeakDir.exists()) {
                    Log.i(TAG, "[*] Trích xuất Piper VITS Tiếng Việt giọng Nam (diemdam)...");
                    copyAssetAlways(context, "vits_vi/model.onnx", modelFile, false);
                    copyAssetAlways(context, "vits_vi/tokens.txt", tokensFile, true);
                    unzipAsset(context, "vits_vi/espeak-ng-data.zip", espeakDir);
                    try (FileOutputStream fos = new FileOutputStream(stampFile)) {
                        fos.write("vits_vi_diemdam_v1".getBytes());
                    }
                    Log.i(TAG, "[✓] Trích xuất Piper VITS Tiếng Việt hoàn tất!");
                }

                OfflineTtsVitsModelConfig vitsCfg = new OfflineTtsVitsModelConfig();
                vitsCfg.setModel(modelFile.getAbsolutePath());
                vitsCfg.setTokens(tokensFile.getAbsolutePath());
                vitsCfg.setDataDir(espeakDir.getAbsolutePath());
                vitsCfg.setNoiseScale(0.50f);
                vitsCfg.setNoiseScaleW(0.65f);
                vitsCfg.setLengthScale(1.0f);

                OfflineTtsModelConfig modelCfg = new OfflineTtsModelConfig();
                modelCfg.setVits(vitsCfg);
                modelCfg.setNumThreads(2);
                modelCfg.setProvider("cpu");

                OfflineTtsConfig cfg = new OfflineTtsConfig();
                cfg.setModel(modelCfg);

                vitsVi = new OfflineTts(null, cfg);
                isInitialized = true;
                statusMessage = "Giọng Nam Tiếng Việt Piper VITS sẵn sàng";
                Log.i(TAG, "[✓] Piper VITS Tiếng Việt giọng Nam (diemdam) sẵn sàng!");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi khởi tạo Piper VITS Tiếng Việt: " + e.getMessage();
                Log.e(TAG, "[!] " + statusMessage, e);
            } finally {
                isInitializing = false;
            }
        }, "MongLink-VitsVi").start();
    }

    public static boolean isReady() {
        return isInitialized && vitsVi != null;
    }

    private static String buildCacheKey(String text, float speedRate, boolean shortTail) {
        return (text == null ? "" : text.trim()) + "|" + Math.round(speedRate * 100f) + "|" + (shortTail ? "1" : "0");
    }

    private static File synthesizeToAlternatingWav(Context context, String text, float speedRate, boolean shortTail) throws Exception {
        float speed = Math.max(0.65f, Math.min(1.4f, speedRate > 0 ? speedRate : 1.0f));
        synchronized (SYNTH_LOCK) {
            if (!isReady()) return null;
            GeneratedAudio audio = vitsVi.generate(text.trim(), 0, speed);
            if (audio == null || audio.getSamples() == null || audio.getSamples().length == 0) {
                return null;
            }
            int slot = (wavSlot++) & 1;
            File wavFile = new File(context.getCacheDir(), "vits_vi_tts_out_" + slot + ".wav");
            writeWav(wavFile, audio.getSamples(), audio.getSampleRate(), shortTail);
            return wavFile;
        }
    }

    public static void preSynthesize(Context context, String text, float speedRate, boolean shortTail) {
        if (!isReady() || text == null || text.trim().isEmpty()) return;
        final String key = buildCacheKey(text, speedRate, shortTail);
        if (key.equals(preSynthKey) && preSynthFuture != null && !preSynthFuture.isCancelled()) {
            return;
        }
        preSynthKey = key;
        final Context appCtx = context.getApplicationContext();
        preSynthFuture = PRE_SYNTH_EXECUTOR.submit(() -> {
            try {
                return synthesizeToAlternatingWav(appCtx, text, speedRate, shortTail);
            } catch (Throwable e) {
                Log.w(TAG, "[!] Lỗi preSynthesize VI: " + e.getMessage());
                return null;
            }
        });
    }

    public static boolean speak(Context context, String text, float speedRate, Runnable onComplete) {
        return speak(context, text, speedRate, false, onComplete);
    }

    public static boolean speak(Context context, String text, float speedRate, boolean shortTail, Runnable onComplete) {
        if (!isReady() || text == null || text.trim().isEmpty()) return false;
        try {
            File wavFile = null;
            String key = buildCacheKey(text, speedRate, shortTail);
            Future<File> pending = preSynthFuture;
            if (key.equals(preSynthKey) && pending != null && !pending.isCancelled()) {
                preSynthKey = null;
                preSynthFuture = null;
                try {
                    wavFile = pending.get();
                } catch (Throwable ignored) {}
            }
            stopPlaybackOnly();
            if (wavFile == null || !wavFile.exists()) {
                wavFile = synthesizeToAlternatingWav(context, text, speedRate, shortTail);
            }
            if (wavFile == null) return false;
            return playWavFile(wavFile, onComplete);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi phát giọng Nam Tiếng Việt: " + e.getMessage(), e);
            return false;
        }
    }

    private static void writeWav(File outFile, float[] rawSamples, int sr, boolean shortTail) throws Exception {
        int lead = Math.max(0, (int) (sr * (shortTail ? 0.025f : 0.05f)));
        int trail = Math.max(0, (int) (sr * (shortTail ? 0.055f : 0.10f)));
        int totalSamples = lead + rawSamples.length + trail;
        int dataBytes = totalSamples * 2;
        try (FileOutputStream fos = new FileOutputStream(outFile)) {
            byte[] header = new byte[44];
            header[0] = 'R'; header[1] = 'I'; header[2] = 'F'; header[3] = 'F';
            writeLeInt(header, 4, 36 + dataBytes);
            header[8] = 'W'; header[9] = 'A'; header[10] = 'V'; header[11] = 'E';
            header[12] = 'f'; header[13] = 'm'; header[14] = 't'; header[15] = ' ';
            writeLeInt(header, 16, 16);
            writeLeShort(header, 20, 1);
            writeLeShort(header, 22, 1);
            writeLeInt(header, 24, sr);
            writeLeInt(header, 28, sr * 2);
            writeLeShort(header, 32, 2);
            writeLeShort(header, 34, 16);
            header[36] = 'd'; header[37] = 'a'; header[38] = 't'; header[39] = 'a';
            writeLeInt(header, 40, dataBytes);
            fos.write(header);

            byte[] pcm = new byte[dataBytes];
            int offset = lead * 2;
            for (float v : rawSamples) {
                if (v > 1.0f) v = 1.0f;
                else if (v < -1.0f) v = -1.0f;
                int s16 = Math.round(v * 32767.0f);
                pcm[offset++] = (byte) (s16 & 0xFF);
                pcm[offset++] = (byte) ((s16 >> 8) & 0xFF);
            }
            fos.write(pcm);
            fos.flush();
        }
    }

    private static void writeLeInt(byte[] b, int off, int v) {
        b[off] = (byte) (v & 0xFF);
        b[off + 1] = (byte) ((v >> 8) & 0xFF);
        b[off + 2] = (byte) ((v >> 16) & 0xFF);
        b[off + 3] = (byte) ((v >> 24) & 0xFF);
    }

    private static void writeLeShort(byte[] b, int off, int v) {
        b[off] = (byte) (v & 0xFF);
        b[off + 1] = (byte) ((v >> 8) & 0xFF);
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
            mediaPlayer.setOnCompletionListener(p -> {
                if (onComplete != null) onComplete.run();
            });
            mediaPlayer.setOnErrorListener((p, what, extra) -> {
                if (onComplete != null) onComplete.run();
                return true;
            });
            mediaPlayer.prepare();
            mediaPlayer.start();
            Log.i(TAG, "[✓] Đang phát giọng Nam Tiếng Việt (diemdam) qua loa ngoài!");
            return true;
        } catch (Exception e) {
            Log.e(TAG, "[!] Lỗi phát audio VITS VI: " + e.getMessage(), e);
            return false;
        }
    }

    public static synchronized void stopPlaybackOnly() {
        if (mediaPlayer != null) {
            try {
                if (mediaPlayer.isPlaying()) mediaPlayer.stop();
                mediaPlayer.reset();
            } catch (Exception ignored) {}
        }
    }

    public static synchronized void stop() {
        preSynthKey = null;
        if (preSynthFuture != null) {
            preSynthFuture.cancel(false);
            preSynthFuture = null;
        }
        stopPlaybackOnly();
    }

    private static void copyAssetAlways(Context context, String assetPath, File destFile, boolean stripCr) throws Exception {
        try (InputStream is = context.getAssets().open(assetPath);
             FileOutputStream fos = new FileOutputStream(destFile)) {
            byte[] buf = new byte[65536];
            int read;
            while ((read = is.read(buf)) != -1) {
                if (stripCr) {
                    for (int i = 0; i < read; i++) {
                        if (buf[i] != '\r') fos.write(buf[i]);
                    }
                } else {
                    fos.write(buf, 0, read);
                }
            }
            fos.flush();
        }
    }

    private static void unzipAsset(Context context, String assetZip, File destDir) throws Exception {
        if (!destDir.exists()) destDir.mkdirs();
        String canonicalDest = destDir.getCanonicalPath() + File.separator;
        try (InputStream is = context.getAssets().open(assetZip);
             ZipInputStream zis = new ZipInputStream(is)) {
            ZipEntry entry;
            byte[] buf = new byte[65536];
            while ((entry = zis.getNextEntry()) != null) {
                File outFile = new File(destDir, entry.getName());
                if (!outFile.getCanonicalPath().startsWith(canonicalDest)) {
                    throw new SecurityException("Zip slip detected: " + entry.getName());
                }
                if (entry.isDirectory()) {
                    outFile.mkdirs();
                } else {
                    File parent = outFile.getParentFile();
                    if (parent != null && !parent.exists()) parent.mkdirs();
                    try (FileOutputStream fos = new FileOutputStream(outFile)) {
                        int n;
                        while ((n = zis.read(buf)) != -1) fos.write(buf, 0, n);
                    }
                }
                zis.closeEntry();
            }
        }
    }
}
