package vn.caobang.police.monglink;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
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
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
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
    private static MediaPlayer mediaPlayer = null;
    private static final Object SYNTH_LOCK = new Object();
    private static final ExecutorService PRE_SYNTH_EXECUTOR = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "MongLink-VitsHmnPreSynth");
        t.setDaemon(true);
        return t;
    });
    private static int wavSlot = 0;
    private static volatile String preSynthKey = null;
    private static volatile Future<File> preSynthFuture = null;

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
        for (String[] rule : CASE_SENSITIVE_ACRONYM_RULES) {
            s = Pattern.compile(rule[0])
                    .matcher(s).replaceAll(Matcher.quoteReplacement(rule[1]));
        }
        for (String[] rule : ACRONYM_RULES) {
            s = Pattern.compile(rule[0], Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE)
                    .matcher(s).replaceAll(Matcher.quoteReplacement(rule[1]));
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
        s = s.replaceAll("\\s*,\\s*,+", ", ").replaceAll("\\s+", " ").trim();

        return Normalizer.normalize(s.toLowerCase(Locale.ROOT), Normalizer.Form.NFD);
    }

    public static synchronized void init(Context context) {
        if (isInitialized || isInitializing) return;
        isInitializing = true;
        statusMessage = "Đang khởi tạo giọng đọc ngoại tuyến...";

        new Thread(() -> {
            try {
                Log.i(TAG, "[*] Đang khởi tạo VITS Piper Voice-1 ONNX Engine (NFD text-phoneme, lengthScale=0.98)...");

                File vitsDir = new File(context.getFilesDir(), "vits");
                if (!vitsDir.exists()) {
                    vitsDir.mkdirs();
                }

                File stampFile = new File(vitsDir, ASSET_VERSION_STAMP);
                File modelFile = new File(vitsDir, "model.onnx");
                File tokensFile = new File(vitsDir, "tokens.txt");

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

                OfflineTtsVitsModelConfig vitsConfig = new OfflineTtsVitsModelConfig();
                vitsConfig.setModel(modelFile.getAbsolutePath());
                vitsConfig.setTokens(tokensFile.getAbsolutePath());
                vitsConfig.setDataDir("");
                vitsConfig.setNoiseScale(0.45f);
                vitsConfig.setNoiseScaleW(0.55f);
                vitsConfig.setLengthScale(0.98f);

                OfflineTtsModelConfig modelConfig = new OfflineTtsModelConfig();
                modelConfig.setVits(vitsConfig);
                modelConfig.setNumThreads(2);
                modelConfig.setProvider("cpu");

                OfflineTtsConfig config = new OfflineTtsConfig();
                config.setModel(modelConfig);

                vitsTts = new OfflineTts(null, config);
                isInitialized = true;
                statusMessage = "Giọng đọc ngoại tuyến đã sẵn sàng";
                Log.i(TAG, "[✓] VITS Piper Voice-1 ONNX Engine sẵn sàng! Sample rate: " + vitsTts.sampleRate() + "Hz");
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

    private static File synthesizeToAlternatingWav(Context context, String text, float rate, boolean shortTail) throws Exception {
        String nfdText = prepareTextForPiper(text);
        float speed = (rate > 0) ? rate : 1.0f;
        int wordCount = nfdText.isEmpty() ? 0 : nfdText.split("\\s+").length;
        // Slightly slower articulation on 1-3 word utterances prevents VITS rushed/slurred onset
        if (wordCount > 0 && wordCount <= 3) {
            speed = Math.max(0.75f, speed * 0.84f);
        }
        Log.i(TAG, "[*] VITS Piper tổng hợp (NFD): \"" + nfdText + "\" (speed=" + speed + ", shortTail=" + shortTail + ")");
        synchronized (SYNTH_LOCK) {
            if (!isReady()) return null;
            GeneratedAudio audio = vitsTts.generate(nfdText, 0, speed);
            if (audio == null || audio.getSamples() == null || audio.getSamples().length == 0) {
                Log.w(TAG, "[!] VITS Piper không sinh được audio cho: " + text);
                return null;
            }
            int slot = (wavSlot++) & 1;
            File wavOut = new File(context.getCacheDir(), "vits_piper_out_" + slot + ".wav");
            writePaddedPcm16Wav(wavOut, audio.getSamples(), audio.getSampleRate(), shortTail);
            return wavOut;
        }
    }

    public static void preSynthesize(Context context, String text, float rate, boolean shortTail) {
        if (!isReady() || text == null || text.trim().isEmpty()) return;
        final String key = buildCacheKey(text, rate, shortTail);
        if (key.equals(preSynthKey) && preSynthFuture != null && !preSynthFuture.isCancelled()) {
            return;
        }
        preSynthKey = key;
        final Context appCtx = context.getApplicationContext();
        preSynthFuture = PRE_SYNTH_EXECUTOR.submit(() -> {
            try {
                return synthesizeToAlternatingWav(appCtx, text, rate, shortTail);
            } catch (Throwable e) {
                Log.w(TAG, "[!] Lỗi preSynthesize Hmong: " + e.getMessage());
                return null;
            }
        });
    }

    public static synchronized boolean speakPhonetic(Context context, String text, float rate, Runnable onComplete) {
        return speakPhonetic(context, text, rate, false, onComplete);
    }

    public static synchronized boolean speakPhonetic(Context context, String text, float rate, boolean shortTail, Runnable onComplete) {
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
            File wavOut = null;
            String key = buildCacheKey(text, rate, shortTail);
            Future<File> pending = preSynthFuture;
            if (key.equals(preSynthKey) && pending != null && !pending.isCancelled()) {
                preSynthKey = null;
                preSynthFuture = null;
                try {
                    wavOut = pending.get();
                } catch (Throwable ignored) {}
            }
            if (wavOut == null || !wavOut.exists()) {
                wavOut = synthesizeToAlternatingWav(context, text, rate, shortTail);
            }
            if (wavOut == null) return false;
            return playWavFile(wavOut, onComplete);
        } catch (Throwable e) {
            Log.e(TAG, "[!] Lỗi speakPhonetic: " + e.getMessage(), e);
            return false;
        }
    }

    /**
     * Write PCM16 mono WAV with lead/tail padding and 20ms smooth fade-out.
     * Uses compact padding (30ms lead / 70ms tail) for mid-stream clauses so sequential
     * chunks flow seamlessly, and full padding (60ms / 220ms) for final utterances.
     */
    private static void writePaddedPcm16Wav(File outFile, float[] rawSamples, int sampleRate, boolean shortTail) throws Exception {
        int sr = (sampleRate > 0) ? sampleRate : 22050;
        int lead = (int) (sr * (shortTail ? 0.03f : 0.06f));
        int tail = (int) (sr * (shortTail ? 0.07f : 0.22f));
        int fade = Math.min(rawSamples.length, (int) (sr * 0.02f));
        int totalSamples = lead + rawSamples.length + tail;
        int dataBytes = totalSamples * 2;

        try (FileOutputStream fos = new FileOutputStream(outFile)) {
            byte[] header = new byte[44];
            header[0] = 'R'; header[1] = 'I'; header[2] = 'F'; header[3] = 'F';
            writeLeInt(header, 4, 36 + dataBytes);
            header[8] = 'W'; header[9] = 'A'; header[10] = 'V'; header[11] = 'E';
            header[12] = 'f'; header[13] = 'm'; header[14] = 't'; header[15] = ' ';
            writeLeInt(header, 16, 16);
            writeLeShort(header, 20, 1); // PCM
            writeLeShort(header, 22, 1); // mono
            writeLeInt(header, 24, sr);
            writeLeInt(header, 28, sr * 2);
            writeLeShort(header, 32, 2);
            writeLeShort(header, 34, 16);
            header[36] = 'd'; header[37] = 'a'; header[38] = 't'; header[39] = 'a';
            writeLeInt(header, 40, dataBytes);
            fos.write(header);

            byte[] pcm = new byte[dataBytes];
            int offset = lead * 2;
            for (int i = 0; i < rawSamples.length; i++) {
                float v = rawSamples[i];
                if (fade > 0 && i >= rawSamples.length - fade) {
                    float gain = (float) (rawSamples.length - 1 - i) / (float) fade;
                    v *= gain;
                }
                if (v > 1.0f) v = 1.0f;
                else if (v < -1.0f) v = -1.0f;
                int s16 = Math.round(v * 32767.0f);
                pcm[offset++] = (byte) (s16 & 0xFF);
                pcm[offset++] = (byte) ((s16 >> 8) & 0xFF);
            }
            fos.write(pcm);
            fos.flush();
        }
    }

    private static void writeLeInt(byte[] b, int off, int v) {
        b[off] = (byte) (v & 0xFF);
        b[off + 1] = (byte) ((v >> 8) & 0xFF);
        b[off + 2] = (byte) ((v >> 16) & 0xFF);
        b[off + 3] = (byte) ((v >> 24) & 0xFF);
    }

    private static void writeLeShort(byte[] b, int off, int v) {
        b[off] = (byte) (v & 0xFF);
        b[off + 1] = (byte) ((v >> 8) & 0xFF);
    }

    private static synchronized boolean playWavFile(File wavFile, Runnable onComplete) {
        try {
            if (mediaPlayer != null) {
                try { mediaPlayer.reset(); } catch (Exception ignored) {}
            } else {
                mediaPlayer = new MediaPlayer();
            }
            mediaPlayer.setAudioAttributes(new AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .build());
            mediaPlayer.setDataSource(wavFile.getAbsolutePath());
            mediaPlayer.setVolume(1.0f, 1.0f);
            mediaPlayer.setOnCompletionListener(player -> {
                if (onComplete != null) onComplete.run();
            });
            mediaPlayer.setOnErrorListener((player, what, extra) -> {
                if (onComplete != null) onComplete.run();
                return true;
            });
            mediaPlayer.prepare();
            mediaPlayer.start();
            Log.i(TAG, "[✓] Đang phát VITS Piper Voice-1 qua loa ngoài thành công!");
            return true;
        } catch (Exception e) {
            Log.e(TAG, "[!] Lỗi phát audio VITS qua MediaPlayer: " + e.getMessage(), e);
            return false;
        }
    }

    public static synchronized void stopPlaybackOnly() {
        if (mediaPlayer != null) {
            try {
                if (mediaPlayer.isPlaying()) mediaPlayer.stop();
                mediaPlayer.reset();
            } catch (Exception ignored) {}
        }
    }

    public static synchronized void stop() {
        preSynthKey = null;
        if (preSynthFuture != null) {
            preSynthFuture.cancel(false);
            preSynthFuture = null;
        }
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
