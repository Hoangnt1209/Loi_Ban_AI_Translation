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

    private static float[] amplify(float[] samples, float gain) {
        float[] boosted = Arrays.copyOf(samples, samples.length);
        for (int index = 0; index < boosted.length; index++) boosted[index] *= gain;
        return boosted;
    }
}
