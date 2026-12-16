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
import java.text.Normalizer;
import java.util.Locale;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class VitsPiperEngineManager {
    private static final String TAG = "VitsPiperEngineManager";
    private static final String ASSET_VERSION_STAMP = "vits_voice1_ft9h_e924_v4_lf.stamp";
    private static volatile OfflineTts vitsTts = null;
    private static volatile boolean isInitialized = false;
    private static volatile boolean isInitializing = false;
    public static volatile String statusMessage = "Chưa khởi tạo giọng đọc ngoại tuyến";
    public static volatile boolean hasError = false;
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
        }, "MongLink-VitsHmnPreSynth");
        t.setDaemon(true);
        return t;
    });
    private static final ExecutorService PLAY_EXECUTOR = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(() -> {
            try { Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO); } catch (Throwable ignored) {}
            r.run();
        }, "MongLink-VitsHmnPlay");
        t.setDaemon(true);
        return t;
    });
    private static final ConcurrentHashMap<String, Future<PcmClip>> PRE_SYNTH_CACHE = new ConcurrentHashMap<>();
    private static final ConcurrentLinkedQueue<String> PRE_SYNTH_ORDER = new ConcurrentLinkedQueue<>();
    private static final int MAX_PRE_SYNTH_ENTRIES = 8;

    private static final class PcmClip {
        final short[] samples;
        final int sampleRate;
        PcmClip(short[] samples, int sampleRate) {
            this.samples = samples;
            this.sampleRate = sampleRate;
        }
    }

    private static final String[] HMONG_DIGITS = {
            "xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"
    };

    private static final Pattern PLATE_PATTERN = Pattern.compile("\\b(\\d{2})([A-Za-z])(\\d?)-(\\d{3})\\.(\\d{2})\\b");
    private static final Pattern DATE_FULL_PATTERN = Pattern.compile("\\b(\\d{1,2})[/-](\\d{1,2})[/-](\\d{4})\\b");
    private static final Pattern DATE_SHORT_PATTERN = Pattern.compile("\\b(\\d{1,2})/(\\d{1,2})\\b");
    private static final Pattern TIME_PATTERN = Pattern.compile("\\b(\\d{1,2}):(\\d{2})\\b");
    private static final Pattern PHONE_PATTERN = Pattern.compile("\\b0\\d{2,3}[\\s.-]?\\d{3}[\\s.-]?\\d{3,4}\\b");
    private static final Pattern LONG_ID_PATTERN = Pattern.compile("\\b\\d{10,16}\\b");
    private static final Pattern MILLIONS_DOT_PATTERN = Pattern.compile("\\b(\\d{1,3})\\.(\\d{3})\\.(\\d{3})\\b");
    private static final Pattern THOUSANDS_DOT_PATTERN = Pattern.compile("\\b(\\d{1,3})\\.(\\d{3})\\b");
    private static final Pattern CURRENCY_D_PATTERN = Pattern.compile("(\\d)\\s*đ\\b");
    private static final Pattern TEMP_C_PATTERN = Pattern.compile("(\\d+(?:,\\d+)?)\\s*°\\s*[Cc]\\b");
    private static final Pattern DEC_PCT_PATTERN = Pattern.compile("(\\d+),(\\d+)\\s*%");
    private static final Pattern PCT_PATTERN = Pattern.compile("(\\d+)\\s*%");
    private static final Pattern DEC_PATTERN = Pattern.compile("(\\d+),(\\d+)");
    private static final Pattern INT_PATTERN = Pattern.compile("\\b(\\d{1,9})\\b");
    // Voice-1 Piper TTS character G2P: written VOV4 'côx' is pronounced /kɔ˧˩/ ('cox', 140x in Voice-1 9h vs 0x 'côx')
    private static final Pattern COX_G2P_PATTERN = Pattern.compile("(?<![\\p{L}\\p{N}_])côx(?![\\p{L}\\p{N}_])", Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE);

    private static final String[][] CASE_SENSITIVE_ACRONYM_RULES = new String[][]{
            {"\\bAI\\b", "ây, ai"},
            {"\\bID\\b", "ai, đi"},
            {"\\bIT\\b", "ai, ti"},
            {"\\bSMS\\b", "ét, em, ét"},
            {"\\bGPS\\b", "gờ, pê, ét"},
            {"\\bATM\\b", "a, tê, em"},
            {"\\bUSB\\b", "u, ét, bê"}
    };

    private static final String[][] ACRONYM_RULES = new String[][]{
            {"\\bCCCD\\b", "căn cước công dân"},
            {"\\bCMND\\b", "chứng minh nhân dân"},
            {"\\bUBND\\b", "ủy ban nhân dân"},
            {"\\bBHYT\\b", "bảo hiểm y tế"},
            {"\\bBHXH\\b", "bảo hiểm xã hội"},
            {"\\bCSGT\\b", "cảnh sát giao thông"},
            {"\\bCAX\\b", "công an xã"},
            {"\\bSĐT\\b", "số điện thoại"},
            {"\\bVNeID\\b", "vi en e ai đi"},
            {"\\bOTP\\b", "ô ti pi"},
            {"\\bQR\\b", "kiu a"},
            {"\\bZalo\\b", "da lô"},
            {"\\bWifi\\b", "oai phai"},
            {"\\bWiFi\\b", "oai phai"},
            {"\\bFacebook\\b", "phây búc"},
            {"\\bWeChat\\b", "uy chát"},
            {"\\bTelegram\\b", "tê lê gram"},
            {"\\bBluetooth\\b", "bờ lu tút"},
            {"\\bDataforlife\\b", "đa ta pho lai"},
            {"\\bAI\\b", "ây ai"},
            {"\\bAK\\b", "a ca"},
            {"\\bCKC\\b", "xê ca xê"},
            {"\\bGPS\\b", "gờ pê ét"},
            {"\\bPDF\\b", "pê đê ép"},
            {"\\bkm/h\\b", "cây số mỗi giờ"},
            {"\\b4G\\b", "plâuz, gờ"},
            {"\\b5G\\b", "tsiz, gờ"},
            {"\\bA1\\b", "a, iz"},
            {"\\bA2\\b", "a, oz"},
            {"\\bB1\\b", "bê, iz"},
            {"\\bB2\\b", "bê, oz"},
            {"\\bkm\\b", "cây số"},
            {"\\bkg\\b", "cir"},
            {"\\bVNĐ\\b", "đồng"},
            {"\\bVND\\b", "đồng"}
    };

    private static final Pattern[] CASE_SENSITIVE_ACRONYM_PATTERNS = new Pattern[CASE_SENSITIVE_ACRONYM_RULES.length];
    private static final Pattern[] ACRONYM_PATTERNS = new Pattern[ACRONYM_RULES.length];
    static {
        for (int i = 0; i < CASE_SENSITIVE_ACRONYM_RULES.length; i++) {
            CASE_SENSITIVE_ACRONYM_PATTERNS[i] = Pattern.compile(CASE_SENSITIVE_ACRONYM_RULES[i][0]);
        }
        for (int i = 0; i < ACRONYM_RULES.length; i++) {
            ACRONYM_PATTERNS[i] = Pattern.compile(ACRONYM_RULES[i][0], Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE);
        }
    }

    private static String hmongInt(int n) {
        if (n < 0) return "âm " + hmongInt(-n);
        if (n < 10) return HMONG_DIGITS[n];
        if (n < 20) return (n == 10) ? "câuv" : "câuv " + HMONG_DIGITS[n - 10];
        if (n < 100) {
            int t = n / 10;
            int u = n % 10;
            return (u == 0) ? (HMONG_DIGITS[t] + " câuv") : (HMONG_DIGITS[t] + " câuv " + HMONG_DIGITS[u]);
        }
        if (n < 1000) {
            int h = n / 100;
            int r = n % 100;
            if (r == 0) return HMONG_DIGITS[h] + " pua";
            if (r < 10) return HMONG_DIGITS[h] + " pua xông " + HMONG_DIGITS[r];
            return HMONG_DIGITS[h] + " pua " + hmongInt(r);
        }
        if (n < 1000000) {
            int k = n / 1000;
            int r = n % 1000;
            if (r == 0) return hmongInt(k) + " cxênhz";
            return hmongInt(k) + " cxênhz " + hmongInt(r);
        }
        if (n < 1000000000) {
            int m = n / 1000000;
            int r = n % 1000000;
            if (r == 0) return hmongInt(m) + " triệu";
            return hmongInt(m) + " triệu " + hmongInt(r);
        }
        StringBuilder sb = new StringBuilder();
        String s = String.valueOf(n);
        for (int i = 0; i < s.length(); i++) {
            if (i > 0) sb.append(' ');
            sb.append(HMONG_DIGITS[s.charAt(i) - '0']);
        }
        return sb.toString();
    }

    private static String spellDigits(String digits) {
        String clean = digits.replaceAll("\\D", "");
        int n = clean.length();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            if (i > 0) {
                boolean pause = (n == 10 && (i == 4 || i == 7))
                        || (n == 11 && (i == 4 || i == 7))
                        || (n >= 12 && i % 3 == 0);
                sb.append(pause ? ", " : " ");
            }
            sb.append(HMONG_DIGITS[clean.charAt(i) - '0']);
        }
        return sb.toString();
    }

    private static String spellVnLetter(char ch) {
        return switch (Character.toUpperCase(ch)) {
            case 'A' -> "a";
            case 'B' -> "bê";
            case 'C' -> "xê";
            case 'D' -> "dê";
            case 'E' -> "e";
            case 'F' -> "ép";
            case 'G' -> "gờ";
            case 'H' -> "hát";
            case 'K' -> "ca";
            case 'L' -> "lờ";
            case 'M' -> "mờ";
            case 'N' -> "nờ";
            case 'P' -> "pê";
            case 'S' -> "ét";
            case 'T' -> "tê";
            case 'U' -> "u";
            case 'V' -> "vê";
            case 'X' -> "ích";
            case 'Y' -> "i";
            case 'Z' -> "dét";
            default -> String.valueOf(Character.toLowerCase(ch));
        };
    }

    /**
     * Chuẩn hóa văn bản tiếng Mông Việt Nam (MVN) trước khi đưa vào Piper VITS (phoneme_type=text):
     * 1. Mở rộng chữ viết tắt hành chính + biển số xe + ngày tháng + giờ + nhiệt độ °C.
     * 2. Đọc SĐT & CCCD 12 số từng chữ số, bỏ dấu chấm hàng nghìn (1.000 -> 1000), % thập phân, thập phân, số nguyên sang MVN.
     * 3. Loại bỏ ký tự OOV (/, °, ngoặc đơn) & phân rã Unicode NFD + chữ thường (khớp 100% tokens.txt của Voice-1).
     */
    public static String prepareTextForPiper(String text) {
        if (text == null) return "";
        String s = Normalizer.normalize(text, Normalizer.Form.NFC).trim();
        for (int i = 0; i < CASE_SENSITIVE_ACRONYM_RULES.length; i++) {
            s = CASE_SENSITIVE_ACRONYM_PATTERNS[i]
                    .matcher(s).replaceAll(Matcher.quoteReplacement(CASE_SENSITIVE_ACRONYM_RULES[i][1]));
        }
        for (int i = 0; i < ACRONYM_RULES.length; i++) {
            s = ACRONYM_PATTERNS[i]
                    .matcher(s).replaceAll(Matcher.quoteReplacement(ACRONYM_RULES[i][1]));
        }

        // License plates FIRST (e.g. 11A-123.45, 11B1-456.78 -> grouped naturally)
        Matcher mPl = PLATE_PATTERN.matcher(s);
        StringBuffer sbPl = new StringBuffer();
        while (mPl.find()) {
            StringBuilder pl = new StringBuilder();
            pl.append(spellDigits(mPl.group(1))).append(' ').append(spellVnLetter(mPl.group(2).charAt(0)));
            if (mPl.group(3) != null && !mPl.group(3).isEmpty()) {
                pl.append(' ').append(spellDigits(mPl.group(3)));
            }
            pl.append(", ").append(spellDigits(mPl.group(4))).append(", ").append(spellDigits(mPl.group(5)));
            mPl.appendReplacement(sbPl, Matcher.quoteReplacement(pl.toString()));
        }
        mPl.appendTail(sbPl);
        s = sbPl.toString();

        // Dates (15/12/2026 or 20-11-1985) before plain integers / OOV '/' removal
        Matcher mDf = DATE_FULL_PATTERN.matcher(s);
        StringBuffer sbDf = new StringBuffer();
        while (mDf.find()) {
            String rep = hmongInt(Integer.parseInt(mDf.group(1))) + ", hli "
                    + hmongInt(Integer.parseInt(mDf.group(2))) + ", shông "
                    + hmongInt(Integer.parseInt(mDf.group(3)));
            mDf.appendReplacement(sbDf, Matcher.quoteReplacement(rep));
        }
        mDf.appendTail(sbDf);
        s = sbDf.toString();

        Matcher mDs = DATE_SHORT_PATTERN.matcher(s);
        StringBuffer sbDs = new StringBuffer();
        while (mDs.find()) {
            String rep = hmongInt(Integer.parseInt(mDs.group(1))) + ", hli " + hmongInt(Integer.parseInt(mDs.group(2)));
            mDs.appendReplacement(sbDs, Matcher.quoteReplacement(rep));
        }
        mDs.appendTail(sbDs);
        s = sbDs.toString();

        // Clock time (08:30 -> zik xour pêz câuv phút)
        Matcher mTm = TIME_PATTERN.matcher(s);
        StringBuffer sbTm = new StringBuffer();
        while (mTm.find()) {
            int hh = Integer.parseInt(mTm.group(1));
            int mm = Integer.parseInt(mTm.group(2));
            String rep = (mm == 0)
                    ? (hmongInt(hh) + " xour")
                    : (hmongInt(hh) + " xour " + hmongInt(mm) + " phút");
            mTm.appendReplacement(sbTm, Matcher.quoteReplacement(rep));
        }
        mTm.appendTail(sbTm);
        s = sbTm.toString();

        // 12-digit CCCD / long numeric IDs (>=10 digits) FIRST before phone & thousands
        Matcher mId = LONG_ID_PATTERN.matcher(s);
        StringBuffer sbId = new StringBuffer();
        while (mId.find()) {
            mId.appendReplacement(sbId, Matcher.quoteReplacement(spellDigits(mId.group(0))));
        }
        mId.appendTail(sbId);
        s = sbId.toString();

        // Phone numbers (0912 345 678 / 0987.654.321 -> digit-by-digit)
        Matcher mPh = PHONE_PATTERN.matcher(s);
        StringBuffer sbPh = new StringBuffer();
        while (mPh.find()) {
            String digits = mPh.group(0).replaceAll("\\D", "");
            mPh.appendReplacement(sbPh, Matcher.quoteReplacement(spellDigits(digits)));
        }
        mPh.appendTail(sbPh);
        s = sbPh.toString();

        // Strip Vietnamese thousands separator dots BEFORE decimals (e.g. 2.500.000 -> 2500000, 1.000 -> 1000)
        s = MILLIONS_DOT_PATTERN.matcher(s).replaceAll("$1$2$3");
        s = THOUSANDS_DOT_PATTERN.matcher(s).replaceAll("$1$2");
        s = CURRENCY_D_PATTERN.matcher(s).replaceAll("$1 đồng");

        // Temperatures (38,5°C -> 38,5 độ xê) and stray degree symbol
        s = TEMP_C_PATTERN.matcher(s).replaceAll("$1 độ xê");
        s = s.replace("°", " độ ");

        // Decimal percentages BEFORE integer percentages (e.g. 10,5% -> câuv phẩy tsiz fênhv pua)
        Matcher mDecPct = DEC_PCT_PATTERN.matcher(s);
        StringBuffer sbDecPct = new StringBuffer();
        while (mDecPct.find()) {
            String rep = hmongInt(Integer.parseInt(mDecPct.group(1))) + " phẩy "
                    + hmongInt(Integer.parseInt(mDecPct.group(2))) + " fênhv pua";
            mDecPct.appendReplacement(sbDecPct, Matcher.quoteReplacement(rep));
        }
        mDecPct.appendTail(sbDecPct);
        s = sbDecPct.toString();

        // Percentages
        Matcher mPct = PCT_PATTERN.matcher(s);
        StringBuffer sbPct = new StringBuffer();
        while (mPct.find()) {
            mPct.appendReplacement(sbPct, Matcher.quoteReplacement(hmongInt(Integer.parseInt(mPct.group(1))) + " fênhv pua"));
        }
        mPct.appendTail(sbPct);
        s = sbPct.toString();

        // Decimals (Vietnamese comma, e.g. 38,5 -> pêz câuv zik phẩy tsiz)
        Matcher mDec = DEC_PATTERN.matcher(s);
        StringBuffer sbDec = new StringBuffer();
        while (mDec.find()) {
            String rep = hmongInt(Integer.parseInt(mDec.group(1))) + " phẩy " + hmongInt(Integer.parseInt(mDec.group(2)));
            mDec.appendReplacement(sbDec, Matcher.quoteReplacement(rep));
        }
        mDec.appendTail(sbDec);
        s = sbDec.toString();

        // Plain integers
        Matcher mInt = INT_PATTERN.matcher(s);
        StringBuffer sbInt = new StringBuffer();
        while (mInt.find()) {
            mInt.appendReplacement(sbInt, Matcher.quoteReplacement(hmongInt(Integer.parseInt(mInt.group(1)))));
        }
        mInt.appendTail(sbInt);
        s = sbInt.toString();

        // Replace remaining OOV symbols (/, parentheses, dashes between words) with clean pause commas
        s = s.replace("/", ", ").replace("(", ", ").replace(")", ", ").replace(" - ", ", ");
        s = COX_G2P_PATTERN.matcher(s).replaceAll("cox");
        s = s.replaceAll("\\s*,\\s*,+", ", ").replaceAll("\\s+", " ").trim();

        return Normalizer.normalize(s.toLowerCase(Locale.ROOT), Normalizer.Form.NFD);
    }

    public static synchronized void reload(Context context) {
        stop();
        PRE_SYNTH_CACHE.clear();
        PRE_SYNTH_ORDER.clear();
        isInitialized = false;
        hasError = false;
        isInitializing = false;
        vitsTts = null;
        init(context);
    }

    public static synchronized void init(Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo giọng đọc ngoại tuyến...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Đang khởi tạo VITS Piper Voice-1 ONNX Engine (NFD text-phoneme, lengthScale=0.98)...");

                File modelFile;
                File tokensFile;
                File activeBundleTts = LanguageBundleManager.resolveActiveTtsDir(context);
                if (activeBundleTts != null
                        && new File(activeBundleTts, "voice.onnx").isFile()
                        && new File(activeBundleTts, "tokens.txt").isFile()) {
                    modelFile = new File(activeBundleTts, "voice.onnx");
                    tokensFile = new File(activeBundleTts, "tokens.txt");
                    Log.i(TAG, "[✓] Nạp Piper VITS TTS từ gói ngôn ngữ đang kích hoạt: " + activeBundleTts.getAbsolutePath());
                } else {
                    File vitsDir = new File(context.getFilesDir(), "vits");
                    if (!vitsDir.exists()) {
                        vitsDir.mkdirs();
                    }

                    File stampFile = new File(vitsDir, ASSET_VERSION_STAMP);
                    modelFile = new File(vitsDir, "model.onnx");
                    tokensFile = new File(vitsDir, "tokens.txt");

                    boolean needRefresh = !stampFile.exists();

                    // 1. Trích xuất model.onnx (~63.5 MB)
                    final long MIN_VITS_SIZE = 60000000L;
                    if (needRefresh || (modelFile.exists() && modelFile.length() < MIN_VITS_SIZE)) {
                        if (modelFile.exists()) modelFile.delete();
                        if (tokensFile.exists()) tokensFile.delete();
                    }
                    if (!modelFile.exists()) {
                        Log.i(TAG, "[*] Trích xuất VITS Piper model.onnx (~63MB)...");
                        File tempVits = new File(vitsDir, "model.onnx.tmp");
                        copyAssetToFile(context, "vits/model.onnx", tempVits);
                        if (tempVits.exists() && tempVits.length() >= MIN_VITS_SIZE) {
                            tempVits.renameTo(modelFile);
                            Log.i(TAG, "[✓] Trích xuất VITS model.onnx hoàn tất!");
                        } else {
                            tempVits.delete();
                            throw new IllegalStateException("Trích xuất VITS model.onnx không đạt kích thước");
                        }
                    }

                    // 2. Trích xuất tokens.txt (NFD text frontend — không cần espeak-ng)
                    if (!tokensFile.exists() || tokensFile.length() == 0) {
                        copyAssetToFile(context, "vits/tokens.txt", tokensFile);
                    }

                    if (!stampFile.exists()) {
                        try (FileOutputStream fos = new FileOutputStream(stampFile)) {
                            fos.write("v2\n".getBytes());
                        }
                    }
                }

                OfflineTtsVitsModelConfig vitsConfig = new OfflineTtsVitsModelConfig();
                vitsConfig.setModel(modelFile.getAbsolutePath());
                vitsConfig.setTokens(tokensFile.getAbsolutePath());
                vitsConfig.setDataDir("");
                vitsConfig.setNoiseScale(0.45f);
                vitsConfig.setNoiseScaleW(0.55f);
                vitsConfig.setLengthScale(0.98f);

                OfflineTtsModelConfig modelConfig = new OfflineTtsModelConfig();
                modelConfig.setVits(vitsConfig);
                modelConfig.setNumThreads(4);
                modelConfig.setProvider("cpu");

                OfflineTtsConfig config = new OfflineTtsConfig();
                config.setModel(modelConfig);

                vitsTts = new OfflineTts(null, config);
                isInitialized = true;
                statusMessage = "Giọng đọc ngoại tuyến đã sẵn sàng";
                Log.i(TAG, "[✓] VITS Piper Voice-1 ONNX Engine sẵn sàng! Sample rate: " + vitsTts.sampleRate() + "Hz");
                // Warm up ONNX Runtime arena asynchronously AFTER marking READY so splash never stalls!
                PRE_SYNTH_EXECUTOR.submit(() -> {
                    synchronized (SYNTH_LOCK) {
                        try {
                            if (vitsTts != null) vitsTts.generate(prepareTextForPiper("nhoz"), 0, 1.0f);
                        } catch (Throwable ignored) {}
                    }
                });
            } catch (Throwable e) {
                hasError = true;
                isInitialized = true;
                statusMessage = "Lỗi nạp giọng đọc: " + e.getMessage();
                Log.e(TAG, "[!] Lỗi nạp VITS Piper Voice Clone: " + e.getMessage(), e);
            } finally {
                isInitializing = false;
            }
        }).start();
    }

    public static boolean isReady() {
        return isInitialized && vitsTts != null;
    }

    private static String buildCacheKey(String text, float rate, boolean shortTail) {
        return (text == null ? "" : text.trim()) + "|" + Math.round(rate * 100f) + "|" + (shortTail ? "1" : "0");
    }

    private static PcmClip synthesizeToPcm(String text, float rate, boolean shortTail) {
        long t0 = System.currentTimeMillis();
        String nfdText = prepareTextForPiper(text);
        float speed = (rate > 0) ? rate : 1.0f;
        int wordCount = nfdText.isEmpty() ? 0 : nfdText.split("\\s+").length;
        // Slightly slower articulation ONLY on standalone 1-3 word utterances (never slow down streaming clause 1!)
        if (!shortTail && wordCount > 0 && wordCount <= 3) {
            speed = Math.max(0.75f, speed * 0.84f);
        }
        synchronized (SYNTH_LOCK) {
            if (!isReady()) return null;
            try { Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO); } catch (Throwable ignored) {}
            GeneratedAudio audio = vitsTts.generate(nfdText, 0, speed);
            if (audio == null || audio.getSamples() == null || audio.getSamples().length == 0) {
                Log.w(TAG, "[!] VITS Piper không sinh được audio cho: " + text);
                return null;
            }
            short[] pcm = buildPaddedPcm16(audio.getSamples(), audio.getSampleRate(), shortTail);
            int sr = audio.getSampleRate() > 0 ? audio.getSampleRate() : 22050;
            Log.i(TAG, "[*] VITS Piper tổng hợp RAM (" + (System.currentTimeMillis() - t0) + "ms, shortTail=" + shortTail + "): \"" + nfdText + "\"");
            return new PcmClip(pcm, sr);
        }
    }

    public static void preSynthesize(Context context, String text, float rate, boolean shortTail) {
        if (!isReady() || text == null || text.trim().isEmpty()) return;
        final String key = buildCacheKey(text, rate, shortTail);
        if (PRE_SYNTH_CACHE.containsKey(key)) return;
        while (PRE_SYNTH_CACHE.size() >= MAX_PRE_SYNTH_ENTRIES) {
            String oldest = PRE_SYNTH_ORDER.poll();
            if (oldest == null) break;
            Future<PcmClip> removed = PRE_SYNTH_CACHE.remove(oldest);
            if (removed != null && !removed.isDone()) {
                try { removed.cancel(false); } catch (Exception ignored) {}
            }
        }
        Future<PcmClip> fut = PRE_SYNTH_EXECUTOR.submit(() -> {
            try {
                return synthesizeToPcm(text, rate, shortTail);
            } catch (Throwable e) {
                Log.w(TAG, "[!] Lỗi preSynthesize Hmong: " + e.getMessage());
                return null;
            }
        });
        PRE_SYNTH_CACHE.put(key, fut);
        PRE_SYNTH_ORDER.offer(key);
    }

    public static boolean speakPhonetic(Context context, String text, float rate, Runnable onComplete) {
        return speakPhonetic(context, text, rate, false, onComplete);
    }

    public static boolean speakPhonetic(Context context, String text, float rate, boolean shortTail, Runnable onComplete) {
        if (!isReady() && isInitializing) {
            Log.i(TAG, "[*] VITS Piper đang trong quá trình nạp, chờ tối đa 5 giây...");
            long start = System.currentTimeMillis();
            while (!isReady() && isInitializing && (System.currentTimeMillis() - start < 5000)) {
                try {
                    Thread.sleep(100);
                } catch (InterruptedException ignored) {}
            }
        }
        if (!isReady()) {
            Log.w(TAG, "[!] VITS Piper chưa sẵn sàng!");
            return false;
        }
        try {
            long t0 = System.currentTimeMillis();
            PcmClip clip = null;
            boolean cacheHit = false;
            String key = buildCacheKey(text, rate, shortTail);
            Future<PcmClip> pending = PRE_SYNTH_CACHE.remove(key);
            if (pending != null && !pending.isCancelled()) {
                try {
                    clip = pending.get();
                    cacheHit = (clip != null);
                } catch (Throwable ignored) {}
            }
            if (clip == null) {
                clip = synthesizeToPcm(text, rate, shortTail);
            }
            if (clip == null) return false;
            Log.i(TAG, "[✓] AudioTrack phát trực tiếp RAM (wait=" + (System.currentTimeMillis() - t0) + "ms, cacheHit=" + cacheHit + ", shortTail=" + shortTail + "): " + text);
            return playPcmClip(clip, shortTail, onComplete);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi speakPhonetic: " + e.getMessage(), e);
            return false;
        }
    }

    /**
     * Trim Piper VITS internal leading/trailing dead silence (~250-400ms per call!) and convert float32 -> PCM16
     * with smooth raised-cosine fade-in/out so consecutive streaming chunks flow seamlessly without stutter.
     */
    private static short[] buildPaddedPcm16(float[] rawSamples, int sampleRate, boolean shortTail) {
        int sr = (sampleRate > 0) ? sampleRate : 22050;
        int start = 0;
        int end = rawSamples.length;
        // Trim dead silence below -44 dBFS (0.006f) while keeping crisp onset/release margin
        final float thresh = 0.006f;
        while (start < end && Math.abs(rawSamples[start]) < thresh) start++;
        while (end > start && Math.abs(rawSamples[end - 1]) < thresh) end--;
        if (start >= end) {
            start = 0;
            end = rawSamples.length;
        } else {
            int keepPre = (int) (sr * (shortTail ? 0.015f : 0.025f));
            int keepPost = (int) (sr * (shortTail ? 0.030f : 0.060f));
            start = Math.max(0, start - keepPre);
            end = Math.min(rawSamples.length, end + keepPost);
        }
        int speechLen = end - start;
        int lead = (int) (sr * (shortTail ? 0.010f : 0.025f));
        int tail = (int) (sr * (shortTail ? 0.030f : 0.120f));
        int fadeIn = Math.min(speechLen / 4, (int) (sr * 0.010f));
        int fadeOut = Math.min(speechLen / 3, (int) (sr * 0.014f));
        short[] pcm = new short[lead + speechLen + tail];
        for (int i = 0; i < speechLen; i++) {
            float v = rawSamples[start + i];
            if (fadeIn > 0 && i < fadeIn) {
                float gain = 0.5f * (1.0f - (float) Math.cos(Math.PI * i / (float) fadeIn));
                v *= gain;
            }
            if (fadeOut > 0 && i >= speechLen - fadeOut) {
                int rem = speechLen - 1 - i;
                float gain = 0.5f * (1.0f - (float) Math.cos(Math.PI * rem / (float) fadeOut));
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
        int bufBytes = Math.max(minBuf * 3, 24576);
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

    private static boolean playPcmClip(PcmClip clip, boolean shortTail, Runnable onComplete) {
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
            while (offset < totalFrames && myGen == PLAYBACK_GEN.get()) {
                int chunk = (offset == 0) ? 1024 : 2048; // Fast 46ms first DMA push for instant audio onset
                int toWrite = Math.min(chunk, totalFrames - offset);
                int written = track.write(clip.samples, offset, toWrite, AudioTrack.WRITE_BLOCKING);
                if (written <= 0) break;
                offset += written;
            }
            if (myGen != PLAYBACK_GEN.get()) return;
            // Gapless streaming handoff: for non-final streaming chunks (shortTail=true), signal completion ~95ms
            // BEFORE hardware DMA finishes so the next RAM-cached chunk appends directly with 0 underrun & 0ms gap!
            long lookaheadFrames = shortTail ? (long) (clip.sampleRate * 0.095f) : 0L;
            long waitTarget = Math.max(0L, targetHead - lookaheadFrames);
            long maxWaitMs = (long) ((totalFrames * 1000L) / Math.max(8000, clip.sampleRate)) + 600L;
            long deadline = System.currentTimeMillis() + maxWaitMs;
            while (myGen == PLAYBACK_GEN.get() && System.currentTimeMillis() < deadline) {
                long curHead = track.getPlaybackHeadPosition() & 0xFFFFFFFFL;
                if (curHead >= waitTarget) break;
                try { Thread.sleep(10); } catch (InterruptedException ignored) { break; }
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
        PRE_SYNTH_ORDER.clear();
        stopPlaybackOnly();
    }

    private static void copyAssetToFile(Context context, String assetPath, File destFile) throws Exception {
        InputStream is = context.getAssets().open(assetPath);
        FileOutputStream fos = new FileOutputStream(destFile);
        byte[] buffer = new byte[65536];
        int read;
        boolean stripCr = assetPath.endsWith(".txt");
        while ((read = is.read(buffer)) != -1) {
            if (stripCr) {
                for (int i = 0; i < read; i++) {
                    if (buffer[i] != '\r') fos.write(buffer[i]);
                }
            } else {
                fos.write(buffer, 0, read);
            }
        }
        fos.flush();
        fos.close();
        is.close();
    }
}
