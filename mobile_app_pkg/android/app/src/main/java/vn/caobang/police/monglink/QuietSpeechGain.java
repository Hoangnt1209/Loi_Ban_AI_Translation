package vn.caobang.police.monglink;

import java.util.Arrays;

final class QuietSpeechGain {
    private QuietSpeechGain() {}

    static float[] forSpeechCheck(float[] samples) {
        float peak = 0;
        for (float sample : samples) peak = Math.max(peak, Math.abs(sample));
        if (peak < 0.003f || peak >= 0.4f) return samples;
        return amplify(samples, Math.min(12f, 0.4f / peak));
    }

    static float[] forRetry(float[] samples, int sampleRate) {
        int frameSize = sampleRate / 50;
        if (frameSize == 0) return samples;
        int frames = samples.length / frameSize;
        if (frames < 20) return samples;

        float peak = 0;
        for (float sample : samples) peak = Math.max(peak, Math.abs(sample));
        if (peak < 0.003f || peak >= 0.05f) return samples;

        float[] levels = new float[frames];
        for (int frame = 0; frame < frames; frame++) {
            double squares = 0;
            for (int sample = frame * frameSize; sample < (frame + 1) * frameSize; sample++) {
                squares += (double) samples[sample] * samples[sample];
            }
            levels[frame] = (float) Math.sqrt(squares / frameSize);
        }
        Arrays.sort(levels);
        if (levels[frames * 9 / 10] < 2.5f * Math.max(levels[frames / 5], 0.0004f)) {
            return samples;
        }

        return amplify(samples, Math.min(36f, 0.55f / peak));
    }

    /**
     * Percentile-RMS (95th) quiet speech boost with tanh soft-limiter.
     * Unlike peak-based checks, a single loud screen-tap spike (peak >= 0.4) at Start/Stop
     * will NEVER disable amplification for quiet Hmong/VI speakers (-26dB -> 0/10 dropouts).
     */
    static float[] forRobustRetry(float[] samples, int sampleRate) {
        if (samples == null || samples.length == 0) return samples;
        int frameSize = Math.max(160, sampleRate / 50); // 20ms frame
        int frames = samples.length / frameSize;
        if (frames < 5) return forSpeechCheck(samples);

        float[] levels = new float[frames];
        for (int f = 0; f < frames; f++) {
            double sq = 0.0;
            int base = f * frameSize;
            for (int i = 0; i < frameSize; i++) {
                float s = samples[base + i];
                sq += (double) s * s;
            }
            levels[f] = (float) Math.sqrt(sq / frameSize);
        }
        Arrays.sort(levels);
        float rms95 = levels[Math.min(frames - 1, (frames * 95) / 100)];
        // Ignore pure silence/room hiss (< 0.0006) and already-loud speech (>= 0.06)
        if (rms95 < 0.0006f || rms95 >= 0.06f) return samples;

        float gain = Math.min(24.0f, 0.08f / rms95);
        float[] boosted = new float[samples.length];
        for (int i = 0; i < samples.length; i++) {
            boosted[i] = (float) Math.tanh(samples[i] * gain);
        }
        return boosted;
    }

    static float computeRms95(float[] samples, int sampleRate) {
        if (samples == null || samples.length == 0) return 0f;
        int frameSize = Math.max(160, sampleRate / 50);
        int frames = samples.length / frameSize;
        if (frames < 1) return 0f;
        float[] levels = new float[frames];
        for (int f = 0; f < frames; f++) {
            double sq = 0.0;
            int base = f * frameSize;
            for (int i = 0; i < frameSize; i++) {
                float s = samples[base + i];
                sq += (double) s * s;
            }
            levels[f] = (float) Math.sqrt(sq / frameSize);
        }
        Arrays.sort(levels);
        return levels[Math.min(frames - 1, (frames * 95) / 100)];
    }

    private static float[] amplify(float[] samples, float gain) {
        float[] boosted = Arrays.copyOf(samples, samples.length);
        for (int index = 0; index < boosted.length; index++) boosted[index] *= gain;
        return boosted;
    }
}
