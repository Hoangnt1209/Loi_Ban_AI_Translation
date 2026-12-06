package vn.caobang.police.monglink;

import android.content.res.AssetManager;
import android.util.Base64;
import android.util.Log;

import java.util.Arrays;

import com.k2fsa.sherpa.onnx.SileroVadModelConfig;
import com.k2fsa.sherpa.onnx.Vad;
import com.k2fsa.sherpa.onnx.VadModelConfig;

final class SpeechEndpointDetector {
    private static final String TAG = "SpeechEndpointDetector";
    private static final float CHAT_SILENCE_SECONDS = 1.95f;
    private static final float GAIN_CHECK_SILENCE_SECONDS = 1.5f;
    private static Vad detector;
    private static Vad gainDetector;
    private static boolean gainDetectorInitialized;
    private static boolean speechDetected;

    private SpeechEndpointDetector() {}

    static synchronized void init(AssetManager assets) {
        if (detector != null) return;
        try {
            detector = createDetector(assets, CHAT_SILENCE_SECONDS);
        } catch (Throwable error) {
            Log.w(TAG, "Offline speech endpoint detector unavailable", error);
        }
    }

    private static Vad createDetector(AssetManager assets, float endSilenceSeconds) {
        SileroVadModelConfig silero = new SileroVadModelConfig();
        silero.setModel("vad/silero_vad.onnx");
        silero.setThreshold(0.60f);
        silero.setMinSpeechDuration(0.36f);
        silero.setMinSilenceDuration(endSilenceSeconds);
        silero.setMaxSpeechDuration(90f);
        VadModelConfig config = new VadModelConfig();
        config.setSileroVadModelConfig(silero);
        config.setSampleRate(16000);
        config.setNumThreads(1);
        return new Vad(assets, config);
    }

    static synchronized boolean detectsSpeechForGain(AssetManager assets, float[] samples) {
        try {
            if (!gainDetectorInitialized) {
                gainDetectorInitialized = true;
                gainDetector = createDetector(assets, GAIN_CHECK_SILENCE_SECONDS);
            }
            if (gainDetector == null) return false;
            gainDetector.reset();
            for (int offset = 0; offset < samples.length; offset += 512) {
                gainDetector.acceptWaveform(Arrays.copyOfRange(samples, offset,
                        Math.min(offset + 512, samples.length)));
            }
            gainDetector.acceptWaveform(new float[8192]);
            gainDetector.flush();
            return !gainDetector.empty();
        } catch (Throwable error) {
            Log.w(TAG, "Offline gain speech detection failed", error);
            return false;
        }
    }

    static synchronized boolean begin() {
        if (detector == null) return false;
        detector.reset();
        speechDetected = false;
        return true;
    }

    static synchronized int acceptPcm(String base64Pcm) {
        if (detector == null || base64Pcm.length() > 12000) return -1;
        try {
            byte[] pcm = Base64.decode(base64Pcm, Base64.NO_WRAP);
            if ((pcm.length & 1) != 0) return -1;
            float[] samples = new float[pcm.length / 2];
            for (int i = 0; i < samples.length; i++) {
                int low = pcm[2 * i] & 0xff;
                int high = pcm[2 * i + 1];
                samples[i] = (short) (low | high << 8) / 32768f;
            }
            detector.acceptWaveform(samples);
            boolean active = detector.isSpeechDetected();
            boolean ended = speechDetected && !active;
            speechDetected = active;
            return ended ? 1 : 0;
        } catch (Throwable error) {
            Log.w(TAG, "Offline speech endpoint detector failed during capture", error);
            return -1;
        }
    }
}
