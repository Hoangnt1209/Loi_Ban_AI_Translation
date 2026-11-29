package vn.caobang.police.monglink;

import org.junit.Test;

import java.util.Arrays;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotSame;
import static org.junit.Assert.assertSame;

public class QuietSpeechGainTest {
    @Test
    public void boostsQuietIntermittentSpeechWithoutChangingTheInput() {
        float[] samples = new float[16000];
        Arrays.fill(samples, 3200, 9600, 0.01f);

        float[] amplified = QuietSpeechGain.forRetry(samples, 16000);

        assertNotSame(samples, amplified);
        assertEquals(0.01f, samples[3200], 0.00001f);
        assertEquals(0.36f, amplified[3200], 0.00001f);
        assertEquals(0f, amplified[10000], 0f);
    }

    @Test
    public void limitsAmplifiedPeak() {
        float[] samples = new float[16000];
        Arrays.fill(samples, 3200, 9600, 0.04f);

        assertEquals(0.55f, QuietSpeechGain.forRetry(samples, 16000)[3200], 0.00001f);
    }

    @Test
    public void leavesSilenceSteadyNoiseAndNormalSpeechUnchanged() {
        float[] silence = new float[16000];
        float[] steadyNoise = new float[16000];
        float[] normalSpeech = new float[16000];
        Arrays.fill(steadyNoise, 0.01f);
        Arrays.fill(normalSpeech, 3200, 9600, 0.3f);

        assertSame(silence, QuietSpeechGain.forRetry(silence, 16000));
        assertSame(steadyNoise, QuietSpeechGain.forRetry(steadyNoise, 16000));
        assertSame(normalSpeech, QuietSpeechGain.forRetry(normalSpeech, 16000));
    }
}
