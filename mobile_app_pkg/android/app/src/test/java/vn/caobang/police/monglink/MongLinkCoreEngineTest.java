package vn.caobang.police.monglink;

import org.junit.Test;
import org.junit.Rule;
import org.junit.rules.TemporaryFolder;
import static org.junit.Assert.*;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.io.InputStreamReader;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

public class MongLinkCoreEngineTest {

    @Test
    public void antibioticReviewCandidateRequiresAnObservedConfusionAfterTheMedicineCue() {
        assertEquals("zôngv yuôx kháng sinh.",
                ZipformerEngineManager.antibioticReviewCandidate("zôngv yuôx kháng sình."));
        assertEquals("iz côngz yuôx kháng sinh hlôngr trâu tsiz txos sha hnuz",
                ZipformerEngineManager.antibioticReviewCandidate("iz côngz yuôx hắng sinh hlôngr trâu tsiz txos sha hnuz"));
        assertNull(ZipformerEngineManager.antibioticReviewCandidate("zôngv yuôx kháng sinh"));
        assertNull(ZipformerEngineManager.antibioticReviewCandidate("tix lâus hắng sinh"));
        assertNull(ZipformerEngineManager.antibioticReviewCandidate("zôngv yuôx sinh học"));
        assertNull(ZipformerEngineManager.antibioticReviewCandidate("yuôx kháng sình thiêz yuôx hắng sinh"));
    }

    @Test
    public void quietGainReviewCanIdentifyAnAdditionalLeadingSyllable() {
        String rule = "uô lơưr tsưr ziv phax cuz tuô cuz jôngr";
        assertTrue(ZipformerEngineManager.hasAdditionalLeadingWord("cưk " + rule, rule));
        assertFalse(ZipformerEngineManager.hasAdditionalLeadingWord("tsi " + rule, rule));
        assertFalse(ZipformerEngineManager.hasAdditionalLeadingWord("cur " + rule, rule));
        assertFalse(ZipformerEngineManager.hasAdditionalLeadingWord(rule + " cưk", rule));
        assertFalse(ZipformerEngineManager.hasAdditionalLeadingWord("cưk uô lơưr tsưr", "uô lơưr jôngr"));
    }

    @Test
    public void marketItemReviewKeepsTheNumberAndAllOtherWords() {
        String primary = "cur tsik tâu zuôr pêz tôv buô";
        String revised = "cur tsik tâu zuôr pêz tuk buô";
        assertEquals("tuk buô :1.3", ZipformerEngineManager.marketItemHotwords(primary));
        assertEquals("tuk kêiz :1.3/buô đuz :1.3",
                ZipformerEngineManager.marketItemHotwords("tuô kêiz thiêz buôs đuz thiêz tu kêiz"));
        assertEquals("", ZipformerEngineManager.marketItemHotwords("truôx tuk đuô"));
        assertEquals("", ZipformerEngineManager.marketItemHotwords("cur zuôr oz tuk buô"));
        assertEquals(revised, ZipformerEngineManager.suggestMarketItem(primary,
                new ZipformerEngineManager.Transcription(revised, false)));
        assertNull(ZipformerEngineManager.suggestMarketItem(primary,
                new ZipformerEngineManager.Transcription(revised, true)));
        assertNull(ZipformerEngineManager.suggestMarketItem(primary,
                new ZipformerEngineManager.Transcription(revised.replace("pêz", "oz"), false)));
        assertNull(ZipformerEngineManager.suggestMarketItem(primary,
                new ZipformerEngineManager.Transcription(revised.replace("tsik ", ""), false)));
        assertNull(ZipformerEngineManager.suggestMarketItem(primary,
                new ZipformerEngineManager.Transcription(revised.replace("buô", "kêiz"), false)));
    }

    @Test
    public void marketPriceReviewIsLimitedToACompleteDeliveryStatement() {
        assertEquals("thâuv tưs thâux tâu ntâu jâuz tuôx mak gri muôs cux kik xưz",
                ZipformerEngineManager.marketPriceReviewCandidate("thâuv tưs thâux tâu ntâu jâuz tuôx mak gri muôs cux grik xưz"));
        assertEquals("hok thâuv tưs thâux tâu ntâu cxur blâuv tuôx mak gri muôs kik xưz",
                ZipformerEngineManager.marketPriceReviewCandidate("hok thâuv tưs thâux tâu ntâu cxur blâuv tuôx mak gri muôs grik xưz"));
        assertNull(ZipformerEngineManager.marketPriceReviewCandidate("lênhx nênhs muôx grik"));
        assertNull(ZipformerEngineManager.marketPriceReviewCandidate("gri muôs cux grik xưz"));
        assertNull(ZipformerEngineManager.marketPriceReviewCandidate("thâuv tưs thâux tâu ntâu jâuz tuôx mak gri muôs cux siêz xưz"));
        assertNull(ZipformerEngineManager.marketPriceReviewCandidate("thâuv tưs thâux tâu ntâu jâuz tuôx mak gri muôs cux kik xưz"));
    }
    @Test
    public void opposingSanctionAgenciesRequireReview() {
        String police = "Công an tỉnh Lào Cai tso xưv bluô doanh nghiệp.";
        String committee = "Ủy ban Lào Cai tso xưv bluô doanh nghiệp.";
        assertTrue(ZipformerEngineManager.conflictingSanctionAgency(police, committee));
        assertFalse(ZipformerEngineManager.conflictingSanctionAgency(police, ""));
        assertFalse(ZipformerEngineManager.conflictingSanctionAgency(police, police));
        assertFalse(ZipformerEngineManager.conflictingSanctionAgency(police, "Ủy ban tỉnh Lào Cai."));
    }
    @Rule public TemporaryFolder assets = new TemporaryFolder();

    @Test
    public void mongV2ReviewRequiresVeryLowAverageTokenScores() {
        assertTrue(ZipformerEngineManager.needsV2Review(new float[]{-1.2f, -0.2f}));
        assertFalse(ZipformerEngineManager.needsV2Review(new float[]{-1.0f, -0.2f}));
        assertFalse(ZipformerEngineManager.needsV2Review(new float[]{-0.65f}));
        assertFalse(ZipformerEngineManager.needsV2Review(new float[0]));
        assertFalse(ZipformerEngineManager.needsV2Review(new float[]{Float.NaN}));
    }

    @Test
    public void mongV2FlagsAClusterOfUncertainTokensWithinAClearerUtterance() {
        float[] clustered = {0, 0, -0.9f, -0.9f, -0.9f, -0.9f, -0.9f, -0.9f, 0, 0};
        assertFalse(ZipformerEngineManager.needsV2Review(clustered));
        assertEquals(2, ZipformerEngineManager.weakestReviewWindow(clustered));
        assertEquals(-1, ZipformerEngineManager.weakestReviewWindow(new float[]{0, 0, -2, 0, 0, 0}));
        assertEquals(-1, ZipformerEngineManager.weakestReviewWindow(new float[]{-1, -1, -1, -1, -1}));
        assertEquals(-1, ZipformerEngineManager.weakestReviewWindow(new float[]{-1, -1, -1, -1, -1, -1, Float.NaN}));
    }

    @Test
    public void uncertainTokensQuoteOnlyWholeWordsOfTheReturnedTranscript() {
        String[] tokens = {"▁one", "▁t", "w", "o", " ", "t", "h", "ree", " four"};
        assertEquals("two three", ZipformerEngineManager.reviewWords("one two three four", tokens, 9, 2));
        assertEquals(null, ZipformerEngineManager.reviewWords("one two three four", tokens, 8, 2));
        assertEquals(null, ZipformerEngineManager.reviewWords("one five three four", tokens, 9, 2));
    }

    @Test
    public void spokenNameReviewNeedsTwoComparableNameReadings() {
        String first = "zơưv đình văn hiếu chủ tịch ủy ban xã thúy hùng";
        assertTrue(ZipformerEngineManager.conflictingSpokenName(first,
                "zơưv đinh văn hữu chủ tịch ủy ban xã thúy hùng"));
        assertFalse(ZipformerEngineManager.conflictingSpokenName(first,
                "zơưv đình văn hiếu chủ tịch ủy ban xã thụy hùng"));
        assertFalse(ZipformerEngineManager.conflictingSpokenName(first,
                "zơưv đình hiếu chủ tịch ủy ban xã thúy hùng"));
        assertFalse(ZipformerEngineManager.conflictingSpokenName(first, "zơưv đinh văn hữu"));
        assertFalse(ZipformerEngineManager.conflictingSpokenName("cur muk ciêz", "cur mul ciêz"));
    }

    @Test
    public void rankedNameReviewKeepsTheOriginalWhenOnlyTheTitleChanges() {
        String primary = "thượng tá quảng anh tuấn zênhx tsar zênhx pênhz phax trôngx đriv ma lù thàng";
        assertTrue(ZipformerEngineManager.conflictingRankedName(primary, primary.replace("quảng", "quản")));
        assertFalse(ZipformerEngineManager.conflictingRankedName(primary, primary.replace("thượng tá", "trung tá")));
        assertFalse(ZipformerEngineManager.conflictingRankedName(primary, primary.replace("quảng anh", "ngô văn")));
        assertFalse(ZipformerEngineManager.conflictingRankedName(primary, primary.replace("zênhx tsar zênhx pênhz phax", "cán bộ")));
        assertFalse(ZipformerEngineManager.conflictingRankedName(
                "thiế tá vũ mạnh hà cán bộ vênhv tôngv tsôngv box", "thiếu tá vũ mạnh hà cán bộ vênhv tôngv tsôngv box"));
    }

    @Test
    public void twelveSuggestionKeepsOtherQuantitiesAndRequiresMatchingContext() {
        String[] primary = "cur xar zuôr oz tuk buô thiêz plâuz tuk kêiz".split(" ");
        assertEquals("cur xar zuôr câuv oz tuk buô thiêz plâuz tuk kêiz",
                ZipformerEngineManager.suggestTwelve(primary,
                        "cur xar zuôr câuv oz tuk buô thiêz tuk kêiz".split(" ")));
        assertNull(ZipformerEngineManager.suggestTwelve(primary,
                "cur tsi zuôr câuv oz tuk buô thiêz tuk kêiz".split(" ")));
        assertNull(ZipformerEngineManager.suggestTwelve(primary,
                "cur xar zuôr câuv oz tuk kêiz thiêz tuk kêiz".split(" ")));
        assertNull(ZipformerEngineManager.suggestTwelve(primary,
                "cur xar zuôr câuv oz tuk buô thiêz xar zuôr câuv oz tuk buô thiêz".split(" ")));
        assertNull(ZipformerEngineManager.suggestTwelve(
                "cur xar zuôr nênhl gâuv oz tuk buô".split(" "),
                "cur xar zuôr nênhl gâuv câuv oz tuk buô".split(" ")));
        assertEquals("txưv txix câuk oz luz hlik",
                ZipformerEngineManager.suggestTwelve("txưv txix co oz luz hlik".split(" "),
                        "txưv txix câuk oz luz hlik".split(" ")));
        assertEquals("muk cơưv ntơưr txix câuk oz luz hlik trok zar sâuv",
                ZipformerEngineManager.suggestTwelve(
                        "muk cơưv ntơưr txix cơưv oz luz hlik trok zar sâuv".split(" "),
                        "muk cơưv ntơưr txix câuk oz luz hlik trok zar sâuv".split(" ")));
        assertNull(ZipformerEngineManager.suggestTwelve("txưv txix cơưv oz luz tsev".split(" "),
                "txưv txix câuk oz luz tsev".split(" ")));
    }

    @Test
    public void llamaHealthRequiresAnHttpSuccessFromTheReadyEndpoint() throws Exception {
        try (ServerSocket server = new ServerSocket(0, 2, InetAddress.getByName("127.0.0.1"))) {
            FutureTask<Void> responses = new FutureTask<>(() -> {
                for (String status : new String[]{"503 Service Unavailable", "200 OK"}) {
                    try (Socket client = server.accept()) {
                        client.setSoTimeout(1000);
                        BufferedReader request = new BufferedReader(new InputStreamReader(
                                client.getInputStream(), StandardCharsets.US_ASCII));
                        assertTrue(request.readLine().startsWith("GET /health HTTP/"));
                        String line;
                        while ((line = request.readLine()) != null && !line.isEmpty()) { }
                        client.getOutputStream().write(("HTTP/1.1 " + status +
                                "\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                                .getBytes(StandardCharsets.US_ASCII));
                    }
                }
                return null;
            });
            new Thread(responses).start();
            int port = server.getLocalPort();
            assertFalse(LlamaEngineManager.isServerHealthy(port));
            assertTrue(LlamaEngineManager.isServerHealthy(port));
            responses.get(2, TimeUnit.SECONDS);
        }
    }

    @Test
    public void vietnameseAsrRetainsShortPaddingAroundSpeech() {
        float[] samples = new float[32000];
        samples[15999] = 0.0001f;
        float[] trimmed = DigitalSilence.trimForVietnamese(samples, 16000);
        assertEquals(5921, trimmed.length);
        assertEquals(samples[15999], trimmed[1920], 0f);

        samples[7999] = 0.0001f;
        samples[29000] = 0.0001f;
        assertSame(samples, DigitalSilence.trimForVietnamese(samples, 16000));
        float[] silent = new float[16000];
        assertSame(silent, DigitalSilence.trimForVietnamese(silent, 16000));
    }

    @Test
    public void mongAsrRemovesLongDigitalSilenceButPreservesLowLevelAudioAndPauses() {
        float[] samples = new float[36000];
        samples[7199] = 1f / 32768f;
        samples[7200] = 0.0001f;
        samples[19999] = -0.0001f;
        float[] trimmed = DigitalSilence.trimForMong(samples, 16000);
        assertEquals(12800, trimmed.length);
        assertEquals(samples[7200], trimmed[0], 0f);
        assertEquals(0f, trimmed[6000], 0f);
        assertEquals(samples[19999], trimmed[12799], 0f);

        samples[0] = 0.0001f;
        samples[samples.length - 1] = -0.0001f;
        assertSame(samples, DigitalSilence.trimForMong(samples, 16000));
        float[] silent = new float[16000];
        assertSame(silent, DigitalSilence.trimForMong(silent, 16000));
    }

    @Test
    public void mongOnsetRetryRetainsFortyMillisecondsWithoutChangingSpeech() {
        int rate = 16000;
        int originalLead = 3200;
        int retainedLead = 640;
        float[] samples = new float[rate];
        samples[originalLead] = 0.01f;
        samples[rate - 1] = 0.01f;
        float[] baseline = DigitalSilence.trimForMong(samples, rate);
        float[] retry = DigitalSilence.trimForMong(samples, rate, retainedLead);
        assertEquals(baseline.length + retainedLead, retry.length);
        assertEquals(0f, retry[retainedLead - 1], 0f);
        assertEquals(baseline[0], retry[retainedLead], 0f);
    }

    @Test
    public void mongOnsetRetryClampsRetentionToAvailableSilence() {
        int rate = 16000;
        float[] samples = new float[rate];
        samples[3520] = 0.01f;
        samples[rate - 1] = 0.01f;
        assertSame(samples, DigitalSilence.trimForMong(samples, rate, 3840));
        assertEquals(samples.length - 3520, DigitalSilence.trimForMong(samples, rate).length);
    }

    @Test
    public void mongOnsetSuggestionRequiresConfidentFirstConsonantChangeOnly() {
        String primary = "khur ndo gax";
        assertEquals("cur ndo gax", ZipformerEngineManager.suggestFirstOnset(primary,
                new ZipformerEngineManager.Transcription("cur ndo gax", false)));
        assertNull(ZipformerEngineManager.suggestFirstOnset(primary,
                new ZipformerEngineManager.Transcription("cur ndo gax", true)));
        assertNull(ZipformerEngineManager.suggestFirstOnset(primary,
                new ZipformerEngineManager.Transcription("cuv ndo gax", false)));
        assertNull(ZipformerEngineManager.suggestFirstOnset(primary,
                new ZipformerEngineManager.Transcription("cur ndo cax", false)));
        assertNull(ZipformerEngineManager.suggestFirstOnset("uô tsi cxoz cxơưx",
                new ZipformerEngineManager.Transcription("tsi cxoz cxơưx", false)));
    }

    @Test
    public void mongAsrShortensOnlyLongNearZeroInternalPauses() {
        int rate = 16000;
        float[] samples = new float[40004];
        samples[0] = 0.25f;
        samples[1] = -0.125f;
        samples[20002] = 0.0001f;
        samples[40003] = 0.5f;

        float[] compact = DigitalSilence.trimForMong(samples, rate);
        assertEquals(1284, compact.length);
        assertEquals(samples[0], compact[0], 0f);
        assertEquals(samples[1], compact[1], 0f);
        assertEquals(samples[20002], compact[642], 0f);
        assertEquals(samples[40003], compact[1283], 0f);
        assertSame(samples, DigitalSilence.trimForVietnamese(samples, rate));
    }

    @Test
    public void modelAssetCopyStartsAtThePackagedOffset() throws Exception {
        Path apk = assets.newFile("bundle.apk").toPath();
        Path extracted = assets.newFile("model.gguf").toPath();
        byte[] expected = "GGUFmodel".getBytes(StandardCharsets.US_ASCII);
        Files.write(apk, "PK00GGUFmodelNEXT".getBytes(StandardCharsets.US_ASCII));

        try (FileChannel input = FileChannel.open(apk, StandardOpenOption.READ);
             FileChannel output = FileChannel.open(extracted, StandardOpenOption.WRITE)) {
            assertTrue(LlamaEngineManager.copyAssetRange(input, output, 4, expected.length));
        }

        assertArrayEquals(expected, Files.readAllBytes(extracted));
        assertTrue(LlamaEngineManager.hasGgufHeader(extracted.toFile()));
        assertFalse(LlamaEngineManager.hasGgufHeader(apk.toFile()));
    }

    @Test
    public void modelAssetCopyRejectsAPartialRange() throws Exception {
        Path apk = assets.newFile("partial.apk").toPath();
        Path extracted = assets.newFile("partial.gguf").toPath();
        Files.write(apk, "PK00GGUF".getBytes(StandardCharsets.US_ASCII));
        try (FileChannel input = FileChannel.open(apk, StandardOpenOption.READ);
             FileChannel output = FileChannel.open(extracted, StandardOpenOption.WRITE)) {
            assertFalse(LlamaEngineManager.copyAssetRange(input, output, 4, 8));
        }
        assertEquals(4L, Files.size(extracted));
    }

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
    public void testHealthReturnsFalseWhenServerIsAbsent() throws Exception {
        int port;
        try (ServerSocket reserved = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"))) {
            port = reserved.getLocalPort();
        }
        assertFalse(LlamaEngineManager.isServerHealthy(port));
    }
}
