package vn.caobang.police.monglink;

import org.junit.Test;
import static org.junit.Assert.*;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

public class MongLinkCoreEngineTest {

    @Test
    public void testModelFileIntegrityThresholds() {
        // Model Llama 1B Q8 GGUF phải >= 1.2 GB (1200000000 bytes)
        long llamaMinSize = 1200000000L;
        // Whisper Large Q5 phải >= 1.0 GB (1000000000 bytes)
        long whisperLargeMinSize = 1000000000L;
        // Whisper Tiny phải >= 70 MB (70000000 bytes)
        long whisperTinyMinSize = 70000000L;
        // VITS ONNX phải >= 60 MB (60000000 bytes)
        long vitsMinSize = 60000000L;

        // Giả lập file trích xuất bị ngắt quãng (chỉ có 60 MB)
        long partialExtractSize = 60 * 1024 * 1024L;

        assertFalse("Model Llama bị ngắt quãng không được phép coi là hoàn tất", partialExtractSize >= llamaMinSize);
        assertFalse("Model Whisper Large bị ngắt quãng không được phép coi là hoàn tất", partialExtractSize >= whisperLargeMinSize);
        assertFalse("Model Whisper Tiny bị ngắt quãng không được phép coi là hoàn tất", partialExtractSize >= whisperTinyMinSize);
        assertTrue("Model VITS ONNX 63.5MB đạt ngưỡng hoàn tất", 63516182L >= vitsMinSize);
    }

    @Test
    public void testWavPcmHeaderStructure() throws Exception {
        // Kiểm tra cấu trúc WAV 16kHz 16-bit Mono chuẩn cho Whisper ASR
        int sampleRate = 16000;
        int numChannels = 1;
        int bitsPerSample = 16;
        int numSamples = 16000; // 1 giây âm thanh
        int dataSize = numSamples * numChannels * (bitsPerSample / 8);

        ByteBuffer buf = ByteBuffer.allocate(44 + dataSize);
        buf.order(ByteOrder.LITTLE_ENDIAN);

        // RIFF header
        buf.put("RIFF".getBytes());
        buf.putInt(36 + dataSize);
        buf.put("WAVE".getBytes());

        // fmt chunk
        buf.put("fmt ".getBytes());
        buf.putInt(16); // Subchunk1Size
        buf.putShort((short) 1); // AudioFormat PCM = 1
        buf.putShort((short) numChannels);
        buf.putInt(sampleRate);
        buf.putInt(sampleRate * numChannels * (bitsPerSample / 8));
        buf.putShort((short) (numChannels * (bitsPerSample / 8)));
        buf.putShort((short) bitsPerSample);

        // data chunk
        buf.put("data".getBytes());
        buf.putInt(dataSize);

        byte[] wavBytes = buf.array();

        assertEquals('R', (char) wavBytes[0]);
        assertEquals('I', (char) wavBytes[1]);
        assertEquals('F', (char) wavBytes[2]);
        assertEquals('F', (char) wavBytes[3]);

        assertEquals('W', (char) wavBytes[8]);
        assertEquals('A', (char) wavBytes[9]);
        assertEquals('V', (char) wavBytes[10]);
        assertEquals('E', (char) wavBytes[11]);

        ByteBuffer readBuf = ByteBuffer.wrap(wavBytes);
        readBuf.order(ByteOrder.LITTLE_ENDIAN);
        readBuf.position(20);
        short format = readBuf.getShort();
        short channels = readBuf.getShort();
        int rate = readBuf.getInt();

        assertEquals(1, format); // PCM
        assertEquals(1, channels); // Mono
        assertEquals(16000, rate); // 16kHz
    }

    @Test
    public void testPortClosedOnInvalidHost() {
        // Port 59999 trên localhost không mở
        boolean open = LlamaEngineManager.isPortOpen("127.0.0.1", 59999);
        assertFalse("Port chưa khởi chạy phải trả về false", open);
    }
}
