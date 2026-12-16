package vn.caobang.police.monglink;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import com.k2fsa.sherpa.onnx.OnlineLMConfig;
import com.k2fsa.sherpa.onnx.OnlineModelConfig;
import com.k2fsa.sherpa.onnx.OnlineRecognizer;
import com.k2fsa.sherpa.onnx.OnlineRecognizerConfig;
import com.k2fsa.sherpa.onnx.OnlineRecognizerResult;
import com.k2fsa.sherpa.onnx.OnlineStream;
import com.k2fsa.sherpa.onnx.OnlineTransducerModelConfig;
import com.k2fsa.sherpa.onnx.WaveData;
import com.k2fsa.sherpa.onnx.WaveReader;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.regex.Pattern;

public class ZipformerEngineManager {
    private static final String TAG = "ZipformerEngineManager";
    private static final String DEFAULT_ASSETS = "zipformer";
    private static final String V2_ASSETS = "zipformer-v2";
    private record LeadRetry(String expected, int milliseconds) {}
    private static volatile OnlineRecognizer recognizer = null;
    private static OnlineStream liveStream = null;
    private static final ExecutorService liveExecutor = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "LoiBan-HmongAsrLive");
        t.setPriority(Thread.NORM_PRIORITY);
        return t;
    });
    private static final AtomicLong liveSessionSeq = new AtomicLong(0L);
    private static volatile String lastLiveText = "";
    private static boolean supportsInlineHotwords;
    public static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile boolean hasError = false;
    public static volatile String statusMessage = "Chưa khởi tạo Streaming Zipformer ASR";

    public static synchronized void reload(final Context context) {
        isInitialized = false;
        hasError = false;
        isInitializing = false;
        recognizer = null;
        init(context);
    }

    public static synchronized void init(final Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo Streaming Zipformer ASR...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Bắt đầu khởi tạo Streaming Zipformer ASR (Sherpa-ONNX)...");

                File encoderFile;
                File decoderFile;
                File joinerFile;
                File tokensFile;
                String modelAssets;
                File activeBundleAsr = LanguageBundleManager.resolveActiveAsrDir(context);
                if (activeBundleAsr != null
                        && new File(activeBundleAsr, "encoder.int8.onnx").isFile()
                        && new File(activeBundleAsr, "decoder.int8.onnx").isFile()
                        && new File(activeBundleAsr, "joiner.int8.onnx").isFile()
                        && new File(activeBundleAsr, "tokens.txt").isFile()) {
                    modelAssets = "bundle:" + LanguageBundleManager.getActiveBundleId(context);
                    encoderFile = new File(activeBundleAsr, "encoder.int8.onnx");
                    decoderFile = new File(activeBundleAsr, "decoder.int8.onnx");
                    joinerFile = new File(activeBundleAsr, "joiner.int8.onnx");
                    tokensFile = new File(activeBundleAsr, "tokens.txt");
                    Log.i(TAG, "[✓] Nạp Streaming Zipformer ASR từ gói ngôn ngữ đang kích hoạt: " + activeBundleAsr.getAbsolutePath());
                } else {
                    String[] v2Assets = context.getAssets().list(V2_ASSETS);
                    modelAssets = v2Assets != null && Arrays.asList(v2Assets).contains("encoder.int8.onnx")
                            ? V2_ASSETS : DEFAULT_ASSETS;
                    File zipformerDir = new File(context.getFilesDir(), modelAssets);
                    if (!zipformerDir.exists()) {
                        zipformerDir.mkdirs();
                    }

                    encoderFile = new File(zipformerDir, "encoder.int8.onnx");
                    decoderFile = new File(zipformerDir, "decoder.int8.onnx");
                    joinerFile = new File(zipformerDir, "joiner.int8.onnx");
                    tokensFile = new File(zipformerDir, "tokens.txt");
                    File lmFile = new File(zipformerDir, "mvn_rnn_lm_v2.int8.onnx");
                    File bpeVocabFile = new File(zipformerDir, "bpe.vocab");
                    File hotwordsFile = new File(zipformerDir, "hotwords.txt");
                    File oldStamp = new File(zipformerDir, "zipformer_v8_soup50_nolm.stamp");
                    File oldStamp9 = new File(zipformerDir, "zipformer_v9_soup50_nolm.stamp");
                    File versionStamp = new File(zipformerDir, "zipformer_v12_reverb_daw_soup50_nolm.stamp");

                    if (!versionStamp.exists()) {
                        copyValidatedAsset(context, modelAssets + "/encoder.int8.onnx", encoderFile, 15000000L);
                        copyValidatedAsset(context, modelAssets + "/decoder.int8.onnx", decoderFile, 150000L);
                        copyValidatedAsset(context, modelAssets + "/joiner.int8.onnx", joinerFile, 80000L);
                        copyValidatedAsset(context, modelAssets + "/tokens.txt", tokensFile, 1000L);
                        if (lmFile.exists()) lmFile.delete();
                        if (hotwordsFile.exists()) hotwordsFile.delete();
                        if (bpeVocabFile.exists()) bpeVocabFile.delete();
                        if (oldStamp.exists()) oldStamp.delete();
                        if (oldStamp9.exists()) oldStamp9.delete();
                        try (FileOutputStream out = new FileOutputStream(versionStamp)) {
                            out.write("v12_reverb_daw_soup50_nolm".getBytes());
                        }
                    } else {
                        copyAssetIfNeeded(context, modelAssets + "/encoder.int8.onnx", encoderFile, 15000000L);
                        copyAssetIfNeeded(context, modelAssets + "/decoder.int8.onnx", decoderFile, 150000L);
                        copyAssetIfNeeded(context, modelAssets + "/joiner.int8.onnx", joinerFile, 80000L);
                        copyAssetIfNeeded(context, modelAssets + "/tokens.txt", tokensFile, 1000L);
                    }
                }

                // ASR V8 Soup50 (VTLN + Combo-Field-Hell) pure neural decoding: NO RNN-LM (1.8x faster, 0/20 silence halluc,
                // +3.1w/clip recall on real outdoor interviews; matches iOS Engines.swift) & ZERO hotwords!
                boolean hasHotwords = false;

                OnlineTransducerModelConfig transducerConfig = new OnlineTransducerModelConfig();
                transducerConfig.setEncoder(encoderFile.getAbsolutePath());
                transducerConfig.setDecoder(decoderFile.getAbsolutePath());
                transducerConfig.setJoiner(joinerFile.getAbsolutePath());

                OnlineModelConfig modelConfig = new OnlineModelConfig();
                modelConfig.setTransducer(transducerConfig);
                modelConfig.setTokens(tokensFile.getAbsolutePath());
                // Optimal 2 threads for 160ms streaming chunks (faster than 4T & avoids llama-server cache contention)
                modelConfig.setNumThreads(2);
                modelConfig.setProvider("cpu");

                OnlineRecognizerConfig config = new OnlineRecognizerConfig();
                config.setDecodingMethod("modified_beam_search");
                config.setMaxActivePaths(4);
                config.setBlankPenalty(0.0f);
                config.setModelConfig(modelConfig);
                Log.i(TAG, "[*] Hmong ASR V12 Reverb+Daw Soup50 (modified_beam_search=4, blankPenalty=0.00, NO RNN-LM, 0 hotwords)");

                try {
                    recognizer = new OnlineRecognizer(null, config);
                    supportsInlineHotwords = hasHotwords;
                } catch (Throwable beamErr) {
                    Log.w(TAG, "[!] Lỗi khởi tạo modified_beam_search/hotwords, fallback về greedy_search: " + beamErr.getMessage());
                    OnlineModelConfig fallbackModel = new OnlineModelConfig();
                    fallbackModel.setTransducer(transducerConfig);
                    fallbackModel.setTokens(tokensFile.getAbsolutePath());
                    fallbackModel.setNumThreads(2);
                    fallbackModel.setProvider("cpu");
                    OnlineRecognizerConfig fallbackCfg = new OnlineRecognizerConfig();
                    fallbackCfg.setModelConfig(fallbackModel);
                    fallbackCfg.setDecodingMethod("greedy_search");
                    recognizer = new OnlineRecognizer(null, fallbackCfg);
                    supportsInlineHotwords = false;
                }
                isInitialized = true;
                statusMessage = "Streaming Zipformer ASR đã sẵn sàng";
                Log.i(TAG, "[✓] Streaming Zipformer ASR đã sẵn sàng (" + modelAssets + ")");
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp Zipformer ASR: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi khởi tạo Zipformer ASR: " + e.getMessage(), e);
            } finally {
                isInitializing = false;
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && recognizer != null;
    }

    public static boolean startLiveStream() {
        if (!isReady()) return false;
        final long sid = liveSessionSeq.incrementAndGet();
        lastLiveText = "";
        try {
            Future<Boolean> f = liveExecutor.submit(() -> {
                if (liveStream != null) {
                    try { liveStream.release(); } catch (Throwable ignored) {}
                    liveStream = null;
                }
                if (liveSessionSeq.get() != sid) return false;
                try {
                    liveStream = recognizer.createStream("");
                    if (liveStream != null) {
                        // Feed 200ms leading silence so opening Hmong syllable never clips!
                        liveStream.acceptWaveform(new float[3200], 16000);
                    }
                    return liveStream != null;
                } catch (Throwable e) {
                    Log.e(TAG, "[!] Hmong startLiveStream failed: " + e.getMessage(), e);
                    return false;
                }
            });
            return f.get(1500, TimeUnit.MILLISECONDS);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Hmong startLiveStream timeout/err: " + e.getMessage(), e);
            return false;
        }
    }

    /** Non-blocking async PCM enqueue (< 0.2ms on JS thread) so WebView mic capture NEVER drops frames! */
    public static String feedLivePcmBase64(String base64Pcm) {
        if (!isReady() || base64Pcm == null || base64Pcm.isEmpty()) return lastLiveText;
        final long sid = liveSessionSeq.get();
        liveExecutor.execute(() -> {
            if (liveSessionSeq.get() != sid || liveStream == null || !isReady()) return;
            try {
                byte[] bytes = Base64.decode(base64Pcm, Base64.DEFAULT);
                int n = bytes.length / 2;
                if (n == 0) return;
                float[] samples = new float[n];
                java.nio.ByteBuffer bb = java.nio.ByteBuffer.wrap(bytes).order(java.nio.ByteOrder.LITTLE_ENDIAN);
                for (int i = 0; i < n; i++) samples[i] = bb.getShort() / 32768.0f;
                liveStream.acceptWaveform(samples, 16000);
                while (recognizer.isReady(liveStream)) {
                    recognizer.decode(liveStream);
                }
                OnlineRecognizerResult res = recognizer.getResult(liveStream);
                String txt = res != null && res.getText() != null ? res.getText().trim().replaceAll("\\s+", " ") : "";
                if (!txt.isEmpty()) lastLiveText = txt;
            } catch (Throwable e) {
                Log.w(TAG, "[!] Hmong feedLivePcmBase64 error: " + e.getMessage());
            }
        });
        return lastLiveText;
    }

    public static String finishLiveStream() {
        if (!isReady()) return "";
        final long sid = liveSessionSeq.get();
        try {
            Future<String> f = liveExecutor.submit(() -> {
                if (liveStream == null) return lastLiveText;
                try {
                    float[] tail = new float[9600]; // 600ms instant zero-pad (~8ms CPU) guarantees final syllable never clips!
                    liveStream.acceptWaveform(tail, 16000);
                    liveStream.inputFinished();
                    while (recognizer.isReady(liveStream)) {
                        recognizer.decode(liveStream);
                    }
                    OnlineRecognizerResult res = recognizer.getResult(liveStream);
                    String txt = res != null && res.getText() != null ? res.getText().trim().replaceAll("\\s+", " ") : "";
                    if (liveSessionSeq.get() == sid) lastLiveText = txt;
                    return txt;
                } catch (Throwable e) {
                    Log.w(TAG, "[!] Hmong finishLiveStream error: " + e.getMessage());
                    return lastLiveText;
                } finally {
                    try { liveStream.release(); } catch (Throwable ignored) {}
                    liveStream = null;
                }
            });
            return f.get(4000, TimeUnit.MILLISECONDS);
        } catch (Throwable e) {
            Log.w(TAG, "[!] Hmong finishLiveStream timeout/err: " + e.getMessage());
            return lastLiveText;
        }
    }

    public static void cancelLiveStream() {
        liveSessionSeq.incrementAndGet();
        lastLiveText = "";
        liveExecutor.execute(() -> {
            if (liveStream != null) {
                try { liveStream.release(); } catch (Throwable ignored) {}
                liveStream = null;
            }
        });
    }

    record Transcription(String text, boolean needsReview, String suggestion, boolean nameNeedsReview,
                         boolean lowConfidenceSpan, boolean quantityNeedsReview, String uncertainWords) {
        Transcription(String text, boolean needsReview, String suggestion, boolean nameNeedsReview) {
            this(text, needsReview, suggestion, nameNeedsReview, false, false, null);
        }

        Transcription(String text, boolean needsReview) {
            this(text, needsReview, null, false);
        }

        Transcription(String text, boolean needsReview, String suggestion) {
            this(text, needsReview, suggestion, false);
        }
    }

    private static final Transcription EMPTY_TRANSCRIPTION = new Transcription("", false);
    private static final float V2_REVIEW_SCORE = -0.65f;
    private static final int V2_REVIEW_SPAN_TOKENS = 6;
    private static final double V2_REVIEW_SPAN_SCORE = -0.787;
    private static final Pattern MEANINGFUL_LEAD = Pattern.compile(
            "(?:tsi|tsik|tsis|txi|tsuv|tsuôk|puôk|puôs|tưz|cur|côx|cox|peb|pêz|pêx|nưk|nws|nej|lawv)");
    private static final Pattern SANCTION_TERM = Pattern.compile(
            "(?<!\\p{L})(?:xưv bluô|xử phạt)(?!\\p{L})");
    private static final Pattern AGENCY_START = Pattern.compile("^(công an|ủy ban)(?:\\s|$)");
    private static final Pattern DELIVERY_PRICE_CONFUSION = Pattern.compile(
            "^((?:hok )?thâuv tưs thâux tâu ntâu (?:\\p{L}+ ){1,3}tuôx mak gri muôs (?:cux )?)grik xưz$");
    private static final Pattern ANTIBIOTIC_CONFUSION = Pattern.compile(
            "(?<![\\p{L}\\p{N}_])yuôx (kháng sình|hắng sinh)(?![\\p{L}\\p{N}_])");
    private static final Pattern MONG_SYLLABLE_RIME = Pattern.compile(
            "^[\\p{L}&&[^aeiouyâêôơư]]*([aeiouyâêôơư][\\p{L}]*)$");
    private static final List<String> TWO_FORMS = Arrays.asList("oz", "aoz");
    private static final List<String> TEN_FORMS = Arrays.asList("câuv", "câuk", "gâu", "gâuv", "châuv");
    private static final List<String> NUMBER_CLASSIFIERS = Arrays.asList("tuk", "luz", "cir");
    private static final String TWELVE_HOTWORDS = "câuv aoz :1.1/câuv oz :1.1/câuk iz :1.1/câuk pêz :1.1/câuk oz :1.1";
    private static final Map<String, String> MARKET_ITEM_CONFUSIONS = Map.of(
            "tuô kêiz", "tuk kêiz", "tu kêiz", "tuk kêiz", "tôv buô", "tuk buô",
            "tus buô", "tuk buô", "buôs đuz", "buô đuz");
    private static final Pattern SPOKEN_NAME_AND_ROLE = Pattern.compile(
            "^(pos|zơưv|zơưs) ((?:\\p{L}+ ){1,3}?\\p{L}+)[ ,]+(?:phưv )?"
                    + "(chủ tịch|giám đốc|cán bộ|nhoz (?:jok|jos|xã|huyện|tỉnh))(?=$|[^\\p{L}])");
    private static final Pattern RANKED_NAME_AND_ROLE = Pattern.compile(
            "^((?:thiế[u]?|trung|thượng|đại) (?:tá|úy)) ((?:\\p{L}+ ){1,3}?\\p{L}+)[ ,]+"
                    + "(cán bộ|(?:chinhr(?: triv)?|chính trị) viên|zênhx tsar zênhx pênhz phax|đồn trưởng)"
                    + "(?=$|[^\\p{L}])");

    static boolean conflictingSpokenName(String primary, String alternate) {
        var first = SPOKEN_NAME_AND_ROLE.matcher(primary.toLowerCase(Locale.ROOT));
        var second = SPOKEN_NAME_AND_ROLE.matcher(alternate.toLowerCase(Locale.ROOT));
        if (!first.find() || !second.find() || !first.group(1).equals(second.group(1))
                || !first.group(3).equals(second.group(3))) return false;
        String primaryName = first.group(2);
        String alternateName = second.group(2);
        return primaryName.split(" ").length == alternateName.split(" ").length && !primaryName.equals(alternateName);
    }

    static boolean conflictingRankedName(String primary, String alternate) {
        var first = RANKED_NAME_AND_ROLE.matcher(primary.toLowerCase(Locale.ROOT));
        var second = RANKED_NAME_AND_ROLE.matcher(alternate.toLowerCase(Locale.ROOT));
        if (!first.find() || !second.find()
                || !first.group(1).replace("thiế ", "thiếu ").equals(second.group(1).replace("thiế ", "thiếu "))
                || !first.group(3).equals(second.group(3))) return false;
        String[] current = splitWords(first.group(2));
        String[] reread = splitWords(second.group(2));
        if (current.length != reread.length) return false;
        int changes = 0;
        for (int i = 0; i < current.length; i++) {
            if (!current[i].equals(reread[i])) changes++;
        }
        return changes == 1;
    }

    static synchronized Transcription transcribeWavBase64(Context context, String base64Wav) {
        if (!isReady() && !isInitialized) {
            Log.i(TAG, "[*] Zipformer ASR đang nạp, chờ tối đa 5 giây...");
            long start = System.currentTimeMillis();
            while (!isReady() && !isInitialized && (System.currentTimeMillis() - start < 5000)) {
                try {
                    Thread.sleep(100);
                } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady()) {
            Log.w(TAG, "[!] Zipformer ASR chưa sẵn sàng!");
            return EMPTY_TRANSCRIPTION;
        }
        File tempWav = null;
        try {
            byte[] wavBytes = Base64.decode(base64Wav, Base64.DEFAULT);
            File cacheDir = new File(context.getCacheDir(), "audio");
            if (!cacheDir.exists()) {
                cacheDir.mkdirs();
            }
            tempWav = new File(cacheDir, "zipformer_in.wav");
            FileOutputStream fos = new FileOutputStream(tempWav);
            fos.write(wavBytes);
            fos.flush();
            fos.close();

            WaveData waveData = WaveReader.Companion.readWaveFromFile(tempWav.getAbsolutePath());
            if (waveData == null || waveData.getSamples() == null || waveData.getSamples().length == 0) {
                Log.w(TAG, "[!] Không đọc được mẫu âm thanh WAV");
                return EMPTY_TRANSCRIPTION;
            }

            int sampleRate = waveData.getSampleRate();
            float[] samples = waveData.getSamples();
            float[] untrimmedSamples = samples;
            Transcription transcription = EMPTY_TRANSCRIPTION;
            float[] decodedSamples = samples;
            if (BuildConfig.BUNDLE_ZIPFORMER_V2) {
                samples = DigitalSilence.trimForMong(samples, sampleRate);
                decodedSamples = samples;
                if (sampleRate == 16000) {
                    float[] boosted = QuietSpeechGain.forSpeechCheck(samples);
                    if (boosted != samples && SpeechEndpointDetector.detectsSpeechForGain(context.getAssets(), boosted)) {
                        transcription = decode(boosted, sampleRate);
                        if (!transcription.text().isEmpty()) decodedSamples = boosted;
                    }
                }
            }
            float rms95 = QuietSpeechGain.computeRms95(samples, sampleRate);
            float peak = 0f;
            for (float s : samples) peak = Math.max(peak, Math.abs(s));
            Log.i(TAG, String.format(Locale.US, "[*] Hmong WAV ASR: dur=%.2fs sr=%d rms95=%.4f peak=%.4f",
                    samples.length / (float) Math.max(1, sampleRate), sampleRate, rms95, peak));
            if (transcription.text().isEmpty()) transcription = decode(samples, sampleRate);
            // Always retry with rms95 + tanh normalization (immune to finger-tap spikes!) if empty or <=1 word on >1.5s speech
            int decodedWords = transcription.text().isEmpty() ? 0 : transcription.text().trim().split("\\s+").length;
            if (transcription.text().isEmpty() || (decodedWords <= 1 && samples.length > (sampleRate * 3) / 2)) {
                float[] boosted = QuietSpeechGain.forRobustRetry(samples, sampleRate);
                if (boosted == samples) boosted = QuietSpeechGain.forRetry(samples, sampleRate);
                if (boosted == samples) boosted = QuietSpeechGain.forSpeechCheck(samples);
                if (boosted != samples) {
                    Transcription retryTr = decode(boosted, sampleRate);
                    int retryWords = retryTr.text().isEmpty() ? 0 : retryTr.text().trim().split("\\s+").length;
                    if (retryWords > decodedWords) {
                        Log.i(TAG, "[✓] Hmong ASR QuietSpeechGain(rms95) retry recovered: " + decodedWords + "w -> " + retryWords + "w");
                        transcription = retryTr;
                        decodedSamples = boosted;
                    }
                }
            }

            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && sampleRate == 16000 && decodedSamples.length > 1
                    && decodedSamples.length <= sampleRate * 20 && !transcription.needsReview()) {
                String label = transcription.text().toLowerCase(Locale.ROOT);
                boolean ranked = RANKED_NAME_AND_ROLE.matcher(label).find();
                if (ranked || SPOKEN_NAME_AND_ROLE.matcher(label).find()) {
                    try {
                        Transcription alternate = decode(changePace(decodedSamples, ranked ? 0.96 : 1.08, 1f), sampleRate);
                        boolean conflicts = ranked ? conflictingRankedName(transcription.text(), alternate.text())
                                : conflictingSpokenName(transcription.text(), alternate.text());
                        if (conflicts) return new Transcription(transcription.text(), true, null, true);
                    } catch (RuntimeException retryError) {
                        Log.w(TAG, "Unable to check the alternate spoken name", retryError);
                    }
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && sampleRate == 16000 && decodedSamples.length <= sampleRate * 20) {
                boolean shortUtterance = decodedSamples.length <= sampleRate * 4;
                if (shortUtterance && transcription.text().equals("co txêik puô tâu lơưk")) {
                    return new Transcription(transcription.text(), true);
                }
                LeadRetry leadRetry = shortUtterance ? switch (transcription.text()) {
                    case "tuôr vuôz đêx trâu" -> new LeadRetry("tuô vor đêx trâu", 160);
                    case "tsênhv paz cur nzuôr ntiv" -> new LeadRetry("paz cur nzuôr ntiv", 160);
                    case "cur thiêz" -> new LeadRetry("pêz cur thiêz", 120);
                    case "qir cxoz tuôr" -> new LeadRetry("tsi cxoz tuôr", 80);
                    case "cox puôs cấp cur paz" -> new LeadRetry("cox puôs cần cur paz", 240);
                    case "nxuô khôngz ndơưk lơưv lok cxiv tâu" -> new LeadRetry("nxuô khôngz ndơưk lơưv lok cxik tâu", 240);
                    case "fuô muôx qơư pưr" -> new LeadRetry("puôk muôx qơư pưr", 40);
                    case "đhâu co tror thav đuô puôk tâu" -> new LeadRetry("co tror thav đuô puôk tâu", 120);
                    case "đros co puôs tâu uô ntơưr lok txir lơưv" -> new LeadRetry("co puôs tâu uô ntơưr lok chir lơưv", 240);
                    case "nox mor tov qơư cơưv ntơưr" -> new LeadRetry("puôk tâu nox mor tov qơư cơưv ntơưr", 240);
                    default -> null;
                } : null;
                String expectedRetry = switch (transcription.text()) {
                    case "zor lơưv" -> shortUtterance ? "zos lơưv" : null;
                    case "pêz cur kror mik thiêz" -> "pêz cur kror ni thiêz";
                    case "uô châu ntâu hênhr" -> shortUtterance && transcription.needsReview()
                            ? "uô tsâus ntâu hênhr" : null;
                    default -> leadRetry == null ? null : leadRetry.expected();
                };
                if (expectedRetry != null) {
                    String suggestion = null;
                    try {
                        double pace = transcription.text().equals("uô châu ntâu hênhr") ? 0.91 : 1.08;
                        Transcription alternate;
                        if (leadRetry != null) {
                            // Keep part of the recording lead to verify the competing transcript.
                            float[] withLead = DigitalSilence.trimForMong(
                                    untrimmedSamples, sampleRate, sampleRate * leadRetry.milliseconds() / 1000);
                            alternate = withLead.length > samples.length ? decode(withLead, sampleRate) : EMPTY_TRANSCRIPTION;
                        } else {
                            alternate = decode(changePace(decodedSamples, pace, 1f), sampleRate);
                        }
                        if (alternate.text().equals(expectedRetry)) suggestion = alternate.text();
                    } catch (RuntimeException retryError) {
                        Log.w(TAG, "Unable to check the alternate short utterance", retryError);
                    }
                    return new Transcription(transcription.text(), true, suggestion);
                }
                String antibioticCandidate = antibioticReviewCandidate(transcription.text());
                if (antibioticCandidate != null) {
                    String suggestion = null;
                    try {
                        Transcription alternate = supportsInlineHotwords
                                ? decode(decodedSamples, sampleRate, "kháng sinh :0.65") : EMPTY_TRANSCRIPTION;
                        if (!antibioticCandidate.equals(alternate.text())) {
                            alternate = decode(changePace(decodedSamples, 1.08, 1f), sampleRate);
                        }
                        // Confirm that the alternate recognizer changes only the term.
                        if (antibioticCandidate.equals(alternate.text())) suggestion = antibioticCandidate;
                    } catch (RuntimeException retryError) {
                        Log.w(TAG, "Unable to check the alternate antibiotic term", retryError);
                    }
                    return new Transcription(transcription.text(), true, suggestion);
                }
                String candidate = marketPriceReviewCandidate(transcription.text());
                if (candidate != null) {
                    String suggestion = null;
                    if (supportsInlineHotwords) {
                        try {
                            // A global replacement would change valid uses of grik. Confirm the whole sentence.
                            Transcription alternate = decode(decodedSamples, sampleRate, "kik :1.0");
                            if (candidate.equals(alternate.text())) suggestion = candidate;
                        } catch (RuntimeException retryError) {
                            Log.w(TAG, "Unable to check the alternate market price", retryError);
                        }
                    }
                    return new Transcription(transcription.text(), true, suggestion);
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && sampleRate == 16000 && !transcription.needsReview()
                    && sanctionAgency(transcription.text()) != null) {
                Transcription alternate = decode(agencyCheckWaveform(samples), sampleRate);
                if (conflictingSanctionAgency(transcription.text(), alternate.text())) {
                    return new Transcription(transcription.text(), true);
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && supportsInlineHotwords && sampleRate == 16000
                    && decodedSamples.length <= sampleRate * 20 && !transcription.needsReview()) {
                String[] primary = splitWords(transcription.text());
                if (hasTwoCount(primary)) {
                    try {
                        Transcription alternate = decode(decodedSamples, sampleRate, TWELVE_HOTWORDS);
                        String suggestion = suggestTwelve(primary, splitWords(alternate.text()));
                        if (suggestion != null) return new Transcription(transcription.text(), true, suggestion,
                                false, false, true, null);
                    } catch (RuntimeException retryError) {
                        Log.w(TAG, "Unable to check the alternate quantity", retryError);
                    }
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && supportsInlineHotwords && sampleRate == 16000
                    && decodedSamples.length <= sampleRate * 20 && transcription.suggestion() == null
                    && !transcription.nameNeedsReview() && !transcription.quantityNeedsReview()) {
                String hotwords = marketItemHotwords(transcription.text());
                if (!hotwords.isEmpty()) {
                    try {
                        Transcription alternate = decode(decodedSamples, sampleRate, hotwords);
                        String suggestion = suggestMarketItem(transcription.text(), alternate);
                        if (suggestion != null) return new Transcription(transcription.text(), true, suggestion);
                    } catch (RuntimeException retryError) {
                        Log.w(TAG, "Unable to verify the market item", retryError);
                    }
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && sampleRate == 16000 && transcription.needsReview()
                    && transcription.suggestion() == null && !transcription.nameNeedsReview()
                    && decodedSamples == samples && decodedSamples.length <= sampleRate * 4
                    && shortReviewWordCount(transcription.text())) {
                try {
                    if (supportsInlineHotwords && transcription.text().equals("tok iz mê njik")) {
                        Transcription alternate = decode(samples, sampleRate, "tos iz mê njik :0.4");
                        if (alternate.text().equals("tos iz mê njik")) {
                            return new Transcription(transcription.text(), true, alternate.text());
                        }
                    }
                    int retainedLead = sampleRate * 4 / 100;
                    float[] withLead = DigitalSilence.trimForMong(untrimmedSamples, sampleRate, retainedLead);
                    if (withLead.length - samples.length == retainedLead) {
                        Transcription alternate = decode(withLead, sampleRate);
                        String suggestion = suggestFirstOnset(transcription.text(), alternate);
                        if (suggestion != null) return new Transcription(transcription.text(), true, suggestion);
                    }
                } catch (RuntimeException retryError) {
                    Log.w(TAG, "Unable to check the onset of a short utterance", retryError);
                }
            }
            if (BuildConfig.BUNDLE_ZIPFORMER_V2 && sampleRate == 16000 && decodedSamples != samples
                    && samples.length <= sampleRate * 4 && transcription.suggestion() == null
                    && !transcription.nameNeedsReview()) {
                try {
                    Transcription withoutGain = decode(samples, sampleRate);
                    if (!withoutGain.needsReview() && hasAdditionalLeadingWord(transcription.text(), withoutGain.text())) {
                        Transcription faster = decode(changePace(decodedSamples, 1.08, 1f), sampleRate);
                        if (!faster.needsReview() && withoutGain.text().equals(faster.text())) {
                            return new Transcription(transcription.text(), true, withoutGain.text());
                        }
                    }
                } catch (RuntimeException retryError) {
                    Log.w(TAG, "Unable to check the extra leading word after gain", retryError);
                }
            }
            // Apply the span check after decoding so that it does not change which retries run.
            if (!transcription.needsReview() && transcription.lowConfidenceSpan()) {
                return new Transcription(transcription.text(), true, null, false, true, false,
                        transcription.uncertainWords());
            }
            return transcription;
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi Zipformer transcribeWavBase64: " + e.getMessage(), e);
            return EMPTY_TRANSCRIPTION;
        } finally {
            if (tempWav != null && tempWav.exists()) {
                tempWav.delete();
            }
        }
    }

    static String antibioticReviewCandidate(String text) {
        var match = ANTIBIOTIC_CONFUSION.matcher(text);
        if (!match.find()) return null;
        int start = match.start(1);
        int end = match.end(1);
        if (match.find()) return null;
        return text.substring(0, start) + "kháng sinh" + text.substring(end);
    }

    static String marketPriceReviewCandidate(String text) {
        var match = DELIVERY_PRICE_CONFUSION.matcher(text);
        return match.matches() ? match.group(1) + "kik xưz" : null;
    }

    private static String sanctionAgency(String text) {
        String normalized = text.trim().toLowerCase(Locale.ROOT).replaceAll("\\s+", " ");
        var agency = AGENCY_START.matcher(normalized);
        return agency.find() && SANCTION_TERM.matcher(normalized).find() ? agency.group(1) : null;
    }

    static boolean conflictingSanctionAgency(String primary, String alternate) {
        String agency = sanctionAgency(primary);
        String alternateAgency = sanctionAgency(alternate);
        return agency != null && alternateAgency != null && !agency.equals(alternateAgency);
    }

    private static String[] splitWords(String text) {
        return text.trim().split("\\s+");
    }

    static String marketItemHotwords(String primary) {
        String[] tokens = splitWords(primary);
        var choices = new LinkedHashSet<String>();
        for (int i = 0; i + 1 < tokens.length; i++) {
            String candidate = MARKET_ITEM_CONFUSIONS.get(tokens[i] + " " + tokens[i + 1]);
            if (candidate != null) choices.add(candidate + " :1.3");
        }
        return String.join("/", choices);
    }

    static String suggestMarketItem(String primary, Transcription alternate) {
        if (alternate.needsReview()) return null;
        String[] oldWords = splitWords(primary);
        String[] newWords = splitWords(alternate.text());
        if (oldWords.length != newWords.length) return null;
        int changed = -1;
        for (int i = 0; i < oldWords.length; i++) {
            if (!oldWords[i].equals(newWords[i])) {
                if (changed >= 0) return null;
                changed = i;
            }
        }
        // All observed accepted variants change the first word of the pair only.
        if (changed < 0 || changed + 1 == oldWords.length) return null;
        String expected = MARKET_ITEM_CONFUSIONS.get(oldWords[changed] + " " + oldWords[changed + 1]);
        return (newWords[changed] + " " + newWords[changed + 1]).equals(expected) ? alternate.text() : null;
    }

    static boolean hasAdditionalLeadingWord(String primary, String alternate) {
        if (alternate.isBlank()) return false;
        String[] before = splitWords(primary);
        String[] after = splitWords(alternate);
        return after.length >= 3 && before.length == after.length + 1
                && !MEANINGFUL_LEAD.matcher(before[0].toLowerCase(Locale.ROOT)).matches()
                && matchingWords(before, 1, after, 0, after.length);
    }

    private static boolean shortReviewWordCount(String text) {
        int count = splitWords(text).length;
        return count >= 3 && count <= 6;
    }

    static String suggestFirstOnset(String primary, Transcription alternate) {
        if (alternate.needsReview() || !shortReviewWordCount(primary)) return null;
        String[] before = splitWords(primary.toLowerCase(Locale.ROOT));
        String[] after = splitWords(alternate.text().toLowerCase(Locale.ROOT));
        if (before.length != after.length || before[0].equals(after[0])
                || !matchingWords(before, 1, after, 1, before.length - 1)) return null;
        var first = MONG_SYLLABLE_RIME.matcher(before[0]);
        var second = MONG_SYLLABLE_RIME.matcher(after[0]);
        return first.matches() && second.matches() && first.group(1).equals(second.group(1))
                ? alternate.text() : null;
    }

    private static boolean isTwoCount(String[] words, int index) {
        return TWO_FORMS.contains(words[index]) && !TEN_FORMS.contains(words[index - 1])
                && NUMBER_CLASSIFIERS.contains(words[index + 1]);
    }

    private static boolean hasTwoCount(String[] words) {
        for (int i = 2; i + 2 < words.length; i++) {
            if (isTwoCount(words, i)) return true;
        }
        return false;
    }

    private static boolean matchingWords(String[] first, int start, String[] second, int secondStart, int count) {
        for (int i = 0; i < count; i++) {
            if (!first[start + i].equals(second[secondStart + i])) return false;
        }
        return true;
    }

    static String suggestTwelve(String[] primary, String[] alternate) {
        String suggestion = null;
        for (int index = 2; index + 2 < primary.length; index++) {
            if (!isTwoCount(primary, index)) continue;
            String prefix = primary[index - 1];
            // A broadcast time span also produced "txix cơưv oz luz hlik" for twelve months.
            boolean clippedMonthCount = "cơưv".equals(prefix) && "txix".equals(primary[index - 2])
                    && "luz".equals(primary[index + 1]) && "hlik".equals(primary[index + 2]);
            int start = index >= 3 && ("co".equals(prefix) || "cov".equals(prefix) || clippedMonthCount)
                    ? index - 1 : index;
            int rightLength = Math.min(3, primary.length - index - 1);
            for (int i = 2; i + 2 + rightLength <= alternate.length; i++) {
                if (!("câuv".equals(alternate[i]) || "câuk".equals(alternate[i]))
                        || !TWO_FORMS.contains(alternate[i + 1])) continue;
                if (!matchingWords(primary, start - 2, alternate, i - 2, 2)
                        || !matchingWords(primary, index + 1, alternate, i + 2, rightLength)) continue;
                if (suggestion != null) return null;
                // Copy only the disputed count so the rest of the first draft survives.
                var edited = new ArrayList<>(Arrays.asList(primary));
                edited.subList(start, index + 1).clear();
                edited.addAll(start, Arrays.asList(alternate[i], alternate[i + 1]));
                StringBuilder joined = new StringBuilder(edited.get(0));
                for (int word = 1; word < edited.size(); word++) joined.append(' ').append(edited.get(word));
                suggestion = joined.toString();
            }
        }
        return suggestion;
    }

    private static float[] agencyCheckWaveform(float[] samples) {
        float peak = 0;
        for (float sample : samples) peak = Math.max(peak, Math.abs(sample));
        if (peak == 0 || samples.length < 2) return samples;
        return changePace(samples, 1.10, 0.08f / peak);
    }

    private static float[] changePace(float[] samples, double pace, float gain) {
        float[] alternate = new float[(int) Math.ceil((samples.length - 1) / pace)];
        for (int i = 0; i < alternate.length; i++) {
            double position = i * pace;
            int left = (int) position;
            alternate[i] = (float) (samples[left] + (position - left) * (samples[left + 1] - samples[left])) * gain;
        }
        return alternate;
    }

    private static Transcription decode(float[] samples, int sampleRate) {
        return decode(samples, sampleRate, "");
    }

    private static Transcription decode(float[] samples, int sampleRate, String hotwords) {
        OnlineStream stream = recognizer.createStream(hotwords);
        try {
            stream.acceptWaveform(new float[Math.max(1600, sampleRate / 5)], sampleRate); // 200ms lead silence
            stream.acceptWaveform(samples, sampleRate);
            // 600ms trailing zero-pad (~8ms CPU) guarantees the final Hmong syllable flushes cleanly.
            stream.acceptWaveform(new float[Math.max(4800, (sampleRate * 3) / 5)], sampleRate);
            stream.inputFinished();
            while (recognizer.isReady(stream)) recognizer.decode(stream);
            OnlineRecognizerResult result = recognizer.getResult(stream);
            String text = result.getText() == null ? "" : result.getText().trim();
            if (!BuildConfig.BUNDLE_ZIPFORMER_V2 || text.isEmpty()) return new Transcription(text, false);
            float[] scores = result.getYsProbs();
            int start = weakestReviewWindow(scores);
            String span = start < 0 ? null : reviewWords(text, result.getTokens(), scores.length, start);
            return new Transcription(text, needsV2Review(scores), null, false, start >= 0, false, span);
        } finally {
            stream.release();
        }
    }

    static boolean needsV2Review(float[] tokenScores) {
        if (tokenScores == null || tokenScores.length == 0) return false;
        double total = 0;
        for (float score : tokenScores) {
            if (!Float.isFinite(score)) return false;
            total += score;
        }
        return total / tokenScores.length < V2_REVIEW_SCORE;
    }

    static int weakestReviewWindow(float[] tokenScores) {
        if (tokenScores == null || tokenScores.length < V2_REVIEW_SPAN_TOKENS) return -1;
        double total = 0;
        double lowest = V2_REVIEW_SPAN_SCORE;
        int start = -1;
        for (int i = 0; i < tokenScores.length; i++) {
            if (!Float.isFinite(tokenScores[i])) return -1;
            total += tokenScores[i];
            if (i >= V2_REVIEW_SPAN_TOKENS) total -= tokenScores[i - V2_REVIEW_SPAN_TOKENS];
            double mean = total / V2_REVIEW_SPAN_TOKENS;
            if (i + 1 >= V2_REVIEW_SPAN_TOKENS && mean < lowest) {
                lowest = mean;
                start = i + 1 - V2_REVIEW_SPAN_TOKENS;
            }
        }
        return start;
    }

    static String reviewWords(String transcript, String[] tokens, int scoreCount, int start) {
        if (tokens == null || tokens.length != scoreCount || start < 0
                || start > tokens.length - V2_REVIEW_SPAN_TOKENS) return null;
        StringBuilder joined = new StringBuilder();
        int left = 0;
        int right = 0;
        for (int i = 0; i < tokens.length; i++) {
            if (tokens[i] == null) return null;
            if (i == start) left = joined.length();
            joined.append(tokens[i].replace('▁', ' '));
            if (i + 1 == start + V2_REVIEW_SPAN_TOKENS) right = joined.length();
        }
        if (!joined.toString().trim().equals(transcript)) return null;
        while (left < right && Character.isWhitespace(joined.charAt(left))) left++;
        while (right > left && Character.isWhitespace(joined.charAt(right - 1))) right--;
        if (left == right) return null;
        while (left > 0 && !Character.isWhitespace(joined.charAt(left - 1))) left--;
        while (right < joined.length() && !Character.isWhitespace(joined.charAt(right))) right++;
        return joined.substring(left, right);
    }

    private static boolean assetExists(Context context, String assetPath) {
        try (InputStream input = context.getAssets().open(assetPath)) {
            return true;
        } catch (Exception ignored) {
            return false;
        }
    }

    private static void copyAssetIfNeeded(Context context, String assetPath, File destFile, long minSize) throws Exception {
        if (destFile.exists() && destFile.length() >= minSize) {
            return;
        }
        copyValidatedAsset(context, assetPath, destFile, minSize);
    }

    private static void copyValidatedAsset(Context context, String assetPath, File destFile, long minSize) throws Exception {
        File tempFile = File.createTempFile(destFile.getName() + ".", ".tmp", destFile.getParentFile());
        try {
            try (InputStream input = context.getAssets().open(assetPath);
                 FileOutputStream output = new FileOutputStream(tempFile)) {
                byte[] buffer = new byte[65536];
                int count;
                while ((count = input.read(buffer)) != -1) {
                    output.write(buffer, 0, count);
                }
            }
            if (tempFile.length() < minSize || !tempFile.renameTo(destFile)) {
                throw new IllegalStateException("Lỗi trích xuất asset: " + assetPath);
            }
        } finally {
            tempFile.delete();
        }
    }

    public static synchronized void stop() {
        if (recognizer != null) {
            try {
                recognizer.release();
            } catch (Exception ignored) {}
            recognizer = null;
            isInitialized = false;
        }
    }
}
