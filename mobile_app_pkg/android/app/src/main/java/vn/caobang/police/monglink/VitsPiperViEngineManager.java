package vn.caobang.police.monglink;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import android.os.Process;
import android.util.Log;

import com.k2fsa.sherpa.onnx.GeneratedAudio;
import com.k2fsa.sherpa.onnx.OfflineTts;
import com.k2fsa.sherpa.onnx.OfflineTtsConfig;
import com.k2fsa.sherpa.onnx.OfflineTtsModelConfig;
import com.k2fsa.sherpa.onnx.OfflineTtsVitsModelConfig;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;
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
    private static final Object SYNTH_LOCK = new Object();
    private static final Object TRACK_LOCK = new Object();
    private static AudioTrack sharedTrack = null;
    private static int sharedTrackSampleRate = 0;
    private static long sharedTrackWrittenFrames = 0L;
    private static final AtomicInteger PLAYBACK_GEN = new AtomicInteger(0);
    private static final ExecutorService PRE_SYNTH_EXECUTOR = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(() -> {
            try { Process.setThreadPriority(Process.THREAD_PRIORITY_AUDIO); } catch (Throwable ignored) {}
            r.run();
        }, "MongLink-VitsViPreSynth");
        t.setDaemon(true);
        return t;
    });
    private static final ExecutorService PLAY_EXECUTOR = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(() -> {
            try { Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO); } catch (Throwable ignored) {}
            r.run();
        }, "MongLink-VitsViPlay");
        t.setDaemon(true);
        return t;
    });
    private static final ConcurrentHashMap<String, Future<PcmClip>> PRE_SYNTH_CACHE = new ConcurrentHashMap<>();

    private static final class PcmClip {
        final short[] samples;
        final int sampleRate;
        PcmClip(short[] samples, int sampleRate) {
            this.samples = samples;
            this.sampleRate = sampleRate;
        }
    }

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
                modelCfg.setNumThreads(4);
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

    private static PcmClip synthesizeToPcm(String text, float speedRate, boolean shortTail) {
        long t0 = System.currentTimeMillis();
        float speed = Math.max(0.65f, Math.min(1.4f, speedRate > 0 ? speedRate : 1.0f));
        synchronized (SYNTH_LOCK) {
            if (!isReady()) return null;
            try { Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO); } catch (Throwable ignored) {}
            GeneratedAudio audio = vitsVi.generate(text.trim(), 0, speed);
            if (audio == null || audio.getSamples() == null || audio.getSamples().length == 0) {
                return null;
            }
            int sr = audio.getSampleRate() > 0 ? audio.getSampleRate() : 22050;
            short[] pcm = buildPaddedPcm16(audio.getSamples(), sr, shortTail);
            Log.i(TAG, "[*] VITS VI tổng hợp RAM (" + (System.currentTimeMillis() - t0) + "ms, shortTail=" + shortTail + "): \"" + text.trim() + "\"");
            return new PcmClip(pcm, sr);
        }
    }

    public static void preSynthesize(Context context, String text, float speedRate, boolean shortTail) {
        if (!isReady() || text == null || text.trim().isEmpty()) return;
        final String key = buildCacheKey(text, speedRate, shortTail);
        if (PRE_SYNTH_CACHE.containsKey(key)) return;
        if (PRE_SYNTH_CACHE.size() >= 6) {
            PRE_SYNTH_CACHE.clear();
        }
        Future<PcmClip> fut = PRE_SYNTH_EXECUTOR.submit(() -> {
            try {
                return synthesizeToPcm(text, speedRate, shortTail);
            } catch (Throwable e) {
                Log.w(TAG, "[!] Lỗi preSynthesize VI: " + e.getMessage());
                return null;
            }
        });
        PRE_SYNTH_CACHE.put(key, fut);
    }

    public static boolean speak(Context context, String text, float speedRate, Runnable onComplete) {
        return speak(context, text, speedRate, false, onComplete);
    }

    public static boolean speak(Context context, String text, float speedRate, boolean shortTail, Runnable onComplete) {
        if (!isReady() || text == null || text.trim().isEmpty()) return false;
        try {
            long t0 = System.currentTimeMillis();
            PcmClip clip = null;
            boolean cacheHit = false;
            String key = buildCacheKey(text, speedRate, shortTail);
            Future<PcmClip> pending = PRE_SYNTH_CACHE.remove(key);
            if (pending != null && !pending.isCancelled()) {
                try {
                    clip = pending.get();
                    cacheHit = (clip != null);
                } catch (Throwable ignored) {}
            }
            if (clip == null) {
                clip = synthesizeToPcm(text, speedRate, shortTail);
            }
            if (clip == null) return false;
            Log.i(TAG, "[✓] AudioTrack VI phát trực tiếp RAM (wait=" + (System.currentTimeMillis() - t0) + "ms, cacheHit=" + cacheHit + ")");
            return playPcmClip(clip, onComplete);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi phát giọng Nam Tiếng Việt: " + e.getMessage(), e);
            return false;
        }
    }

    private static short[] buildPaddedPcm16(float[] rawSamples, int sr, boolean shortTail) {
        int lead = Math.max(0, (int) (sr * (shortTail ? 0.015f : 0.030f)));
        int trail = Math.max(0, (int) (sr * (shortTail ? 0.050f : 0.095f)));
        int fade = Math.min(rawSamples.length, (int) (sr * 0.015f));
        short[] pcm = new short[lead + rawSamples.length + trail];
        for (int i = 0; i < rawSamples.length; i++) {
            float v = rawSamples[i];
            if (fade > 0 && i >= rawSamples.length - fade) {
                float gain = (float) (rawSamples.length - 1 - i) / (float) fade;
                v *= gain;
            }
            if (v > 1.0f) v = 1.0f;
            else if (v < -1.0f) v = -1.0f;
            pcm[lead + i] = (short) Math.round(v * 32767.0f);
        }
        return pcm;
    }

    private static AudioTrack ensureTrackLocked(int sr) {
        if (sharedTrack != null && sharedTrackSampleRate == sr
                && sharedTrack.getState() == AudioTrack.STATE_INITIALIZED) {
            return sharedTrack;
        }
        if (sharedTrack != null) {
            try { sharedTrack.release(); } catch (Exception ignored) {}
            sharedTrack = null;
        }
        int minBuf = AudioTrack.getMinBufferSize(sr, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT);
        int bufBytes = Math.max(minBuf * 2, 16384);
        sharedTrack = new AudioTrack.Builder()
                .setAudioAttributes(new AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .build())
                .setAudioFormat(new AudioFormat.Builder()
                        .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(sr)
                        .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                        .build())
                .setBufferSizeInBytes(bufBytes)
                .setTransferMode(AudioTrack.MODE_STREAM)
                .build();
        sharedTrackSampleRate = sr;
        sharedTrackWrittenFrames = 0L;
        return sharedTrack;
    }

    private static boolean playPcmClip(PcmClip clip, Runnable onComplete) {
        final int myGen = PLAYBACK_GEN.incrementAndGet();
        PLAY_EXECUTOR.execute(() -> {
            if (myGen != PLAYBACK_GEN.get()) return;
            AudioTrack track;
            final long targetHead;
            synchronized (TRACK_LOCK) {
                if (myGen != PLAYBACK_GEN.get()) return;
                track = ensureTrackLocked(clip.sampleRate);
                if (track.getPlayState() != AudioTrack.PLAYSTATE_PLAYING) {
                    track.play();
                }
                long curHead = track.getPlaybackHeadPosition() & 0xFFFFFFFFL;
                if (sharedTrackWrittenFrames < curHead) {
                    sharedTrackWrittenFrames = curHead;
                }
                sharedTrackWrittenFrames += clip.samples.length;
                targetHead = sharedTrackWrittenFrames;
            }
            final int totalFrames = clip.samples.length;
            int offset = 0;
            final int chunk = 2048;
            while (offset < totalFrames && myGen == PLAYBACK_GEN.get()) {
                int toWrite = Math.min(chunk, totalFrames - offset);
                int written = track.write(clip.samples, offset, toWrite, AudioTrack.WRITE_BLOCKING);
                if (written <= 0) break;
                offset += written;
            }
            if (myGen != PLAYBACK_GEN.get()) return;
            long maxWaitMs = (long) ((totalFrames * 1000L) / Math.max(8000, clip.sampleRate)) + 600L;
            long deadline = System.currentTimeMillis() + maxWaitMs;
            while (myGen == PLAYBACK_GEN.get() && System.currentTimeMillis() < deadline) {
                long curHead = track.getPlaybackHeadPosition() & 0xFFFFFFFFL;
                if (curHead >= targetHead) break;
                try { Thread.sleep(15); } catch (InterruptedException ignored) { break; }
            }
            if (myGen == PLAYBACK_GEN.get() && onComplete != null) {
                onComplete.run();
            }
        });
        return true;
    }

    public static void stopPlaybackOnly() {
        PLAYBACK_GEN.incrementAndGet();
        synchronized (TRACK_LOCK) {
            if (sharedTrack != null) {
                try {
                    if (sharedTrack.getPlayState() == AudioTrack.PLAYSTATE_PLAYING) {
                        sharedTrack.pause();
                    }
                    sharedTrack.flush();
                    sharedTrackWrittenFrames = sharedTrack.getPlaybackHeadPosition() & 0xFFFFFFFFL;
                } catch (Exception ignored) {}
            }
        }
    }

    public static void stop() {
        for (Future<PcmClip> f : PRE_SYNTH_CACHE.values()) {
            try { f.cancel(false); } catch (Exception ignored) {}
        }
        PRE_SYNTH_CACHE.clear();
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
