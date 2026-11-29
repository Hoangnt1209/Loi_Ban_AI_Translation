package vn.caobang.police.monglink;

import java.util.ArrayList;
import java.util.Arrays;

final class DigitalSilence {
    private static final float PCM_LSB = 1f / 32768f;

    private DigitalSilence() {}

    static float[] trimForMong(float[] samples, int sampleRate) {
        return trimForMong(samples, sampleRate, 0);
    }

    static float[] trimForMong(float[] samples, int sampleRate, int retainedLead) {
        // The streaming recognizer attaches its own half-second at the end.
        float[] trimmed = trim(samples, sampleRate * 8 / 100, retainedLead, sampleRate * 3 / 4, 0);
        return shortenDigitalPauses(trimmed, sampleRate);
    }

    static float[] trimForVietnamese(float[] samples, int sampleRate) {
        // Leave a short lead and tail for the offline recognizer.
        return trim(samples, sampleRate / 2, sampleRate * 12 / 100, sampleRate * 3 / 4, sampleRate / 4);
    }

    private static float[] shortenDigitalPauses(float[] samples, int sampleRate) {
        int minimumPause = sampleRate * 115 / 100;
        int retainedSilence = sampleRate * 4 / 100;
        ArrayList<int[]> omissions = null;
        int omittedSamples = 0;
        int pos = 0;
        while (pos < samples.length) {
            if (!isDigitalSilence(samples[pos])) {
                pos++;
                continue;
            }
            int start = pos;
            while (pos < samples.length && isDigitalSilence(samples[pos])) pos++;
            // Retain a small gap between speech spans. Apply this only to
            // near-zero PCM, which excludes ordinary room noise and soft speech.
            if (start > 0 && pos < samples.length && pos - start >= minimumPause) {
                if (omissions == null) omissions = new ArrayList<>();
                int from = start + retainedSilence;
                omissions.add(new int[]{from, pos});
                omittedSamples += pos - from;
            }
        }
        if (omissions == null) return samples;

        float[] compact = new float[samples.length - omittedSamples];
        int source = 0;
        int destination = 0;
        for (int[] omission : omissions) {
            int span = omission[0] - source;
            System.arraycopy(samples, source, compact, destination, span);
            destination += span;
            source = omission[1];
        }
        System.arraycopy(samples, source, compact, destination, samples.length - source);
        return compact;
    }

    private static boolean isDigitalSilence(float sample) {
        return Math.abs(sample) <= PCM_LSB;
    }

    private static float[] trim(float[] samples, int minimumLead, int retainedLead, int minimumTail, int retainedTail) {
        int start = 0;
        while (start < samples.length && isDigitalSilence(samples[start])) {
            start++;
        }
        if (start == samples.length) return samples;

        int end = samples.length;
        while (end > start && isDigitalSilence(samples[end - 1])) {
            end--;
        }
        start = start < minimumLead ? 0 : Math.max(0, start - retainedLead);
        end = samples.length - end < minimumTail ? samples.length : end + retainedTail;
        return start == 0 && end == samples.length ? samples : Arrays.copyOfRange(samples, start, end);
    }
}
