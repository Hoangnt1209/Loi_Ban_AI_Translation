package vn.caobang.police.monglink;

import android.content.Context;
import android.os.Environment;

import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * Modular 54-Ethnic-Groups Offline Language Bundle Manager.
 *
 * Manages verified language bundles stored under {@code filesDir/bundles/<bundle_id>/}:
 *   - Atomic ZIP extraction with Zip-Slip path traversal protection
 *   - Mandatory SHA-256 verification of every artifact declared in {@code manifest.json}
 *   - Active bundle selection with automatic fallback to built-in APK Hmong assets
 *   - 100% offline local ZIP scanner ({@code /sdcard/Download/LoiBan/bundles/})
 */
public class LanguageBundleManager {
    public static final String BUILTIN_BUNDLE_ID = "hmn_vn_builtin";
    private static final String BUNDLES_DIR_NAME = "bundles";
    private static final String ACTIVE_FILE_NAME = "active_bundle.txt";
    private static final String MANIFEST_FILE_NAME = "manifest.json";

    private static final Pattern ARTIFACT_ENTRY_PATTERN = Pattern.compile(
            "\"([A-Za-z0-9_\\-]+)\"\\s*:\\s*\\{([^{}]*)\\}",
            Pattern.DOTALL
    );

    public static final class InstallResult {
        public final boolean ok;
        public final String bundleId;
        public final String displayName;
        public final String message;

        public InstallResult(boolean ok, String bundleId, String displayName, String message) {
            this.ok = ok;
            this.bundleId = bundleId == null ? "" : bundleId;
            this.displayName = displayName == null ? "" : displayName;
            this.message = message == null ? "" : message;
        }

        public String toJson() {
            return "{"
                    + "\"ok\":" + ok
                    + ",\"bundle_id\":" + jsonString(bundleId)
                    + ",\"display_name\":" + jsonString(displayName)
                    + ",\"message\":" + jsonString(message)
                    + "}";
        }
    }

    public static File getBundlesRoot(Context context) {
        File dir = new File(context.getFilesDir(), BUNDLES_DIR_NAME);
        if (!dir.exists()) {
            dir.mkdirs();
        }
        return dir;
    }

    public static String getActiveBundleId(Context context) {
        return getActiveBundleId(getBundlesRoot(context));
    }

    public static String getActiveBundleId(File bundlesRoot) {
        File activeFile = new File(bundlesRoot, ACTIVE_FILE_NAME);
        if (!activeFile.isFile()) {
            return BUILTIN_BUNDLE_ID;
        }
        try {
            String id = readTextFile(activeFile).trim();
            if (id.isEmpty() || BUILTIN_BUNDLE_ID.equals(id)) {
                return BUILTIN_BUNDLE_ID;
            }
            File dir = new File(bundlesRoot, id);
            if (dir.isDirectory() && new File(dir, MANIFEST_FILE_NAME).isFile()) {
                return id;
            }
        } catch (Exception ignored) {
        }
        return BUILTIN_BUNDLE_ID;
    }

    public static boolean setActiveBundleId(File bundlesRoot, String bundleId) {
        String target = (bundleId == null || bundleId.trim().isEmpty()) ? BUILTIN_BUNDLE_ID : bundleId.trim();
        if (!BUILTIN_BUNDLE_ID.equals(target)) {
            File dir = new File(bundlesRoot, target);
            if (!dir.isDirectory() || !new File(dir, MANIFEST_FILE_NAME).isFile()) {
                return false;
            }
        }
        if (!bundlesRoot.exists()) {
            bundlesRoot.mkdirs();
        }
        File activeFile = new File(bundlesRoot, ACTIVE_FILE_NAME);
        try (FileOutputStream out = new FileOutputStream(activeFile)) {
            out.write(target.getBytes(StandardCharsets.UTF_8));
            return true;
        } catch (IOException e) {
            return false;
        }
    }

    public static File resolveActiveAsrDir(Context context) {
        return resolveActiveSubdir(getBundlesRoot(context), "asr", "encoder.int8.onnx");
    }

    public static File resolveActiveTtsDir(Context context) {
        return resolveActiveSubdir(getBundlesRoot(context), "tts", "voice.onnx");
    }

    public static File resolveActiveSubdir(File bundlesRoot, String subdir, String requiredFile) {
        String activeId = getActiveBundleId(bundlesRoot);
        if (BUILTIN_BUNDLE_ID.equals(activeId)) {
            return null;
        }
        File dir = new File(new File(bundlesRoot, activeId), subdir);
        if (dir.isDirectory() && new File(dir, requiredFile).isFile()) {
            return dir;
        }
        return null;
    }

    public static boolean deleteBundle(File bundlesRoot, String bundleId) {
        if (bundleId == null || bundleId.trim().isEmpty() || BUILTIN_BUNDLE_ID.equals(bundleId.trim())) {
            return false;
        }
        String cleanId = sanitizeId(bundleId.trim());
        File dir = new File(bundlesRoot, cleanId);
        if (!dir.isDirectory()) {
            return false;
        }
        if (cleanId.equals(getActiveBundleId(bundlesRoot))) {
            setActiveBundleId(bundlesRoot, BUILTIN_BUNDLE_ID);
        }
        return deleteRecursive(dir);
    }

    /**
     * Atomically extracts a language bundle ZIP into a staging directory, validates manifest.json
     * and every artifact SHA-256 digest, then promotes it into {@code bundlesRoot/<bundle_id>/}.
     */
    public static InstallResult installBundleFromZip(File bundlesRoot, File zipFile) {
        if (zipFile == null || !zipFile.isFile()) {
            return new InstallResult(false, "", "", "Không tìm thấy tệp gói ngôn ngữ .zip");
        }
        if (!bundlesRoot.exists()) {
            bundlesRoot.mkdirs();
        }

        File stagingDir = new File(bundlesRoot, ".staging_" + System.currentTimeMillis());
        try {
            if (!stagingDir.mkdirs()) {
                return new InstallResult(false, "", "", "Không thể tạo thư mục giải nén tạm");
            }

            // 1. Safe ZIP extraction with Zip-Slip traversal guard
            String canonicalStaging = stagingDir.getCanonicalPath() + File.separator;
            try (ZipInputStream zis = new ZipInputStream(new BufferedInputStream(new FileInputStream(zipFile)))) {
                ZipEntry entry;
                byte[] buf = new byte[16384];
                while ((entry = zis.getNextEntry()) != null) {
                    String name = entry.getName().replace('\\', '/');
                    if (name.startsWith("/") || name.contains("..")) {
                        return new InstallResult(false, "", "", "Từ chối gói có đường dẫn không an toàn: " + name);
                    }
                    File outFile = new File(stagingDir, name);
                    String canonicalOut = outFile.getCanonicalPath();
                    if (!canonicalOut.startsWith(canonicalStaging)) {
                        return new InstallResult(false, "", "", "Phát hiện đường dẫn vượt thư mục đích");
                    }
                    if (entry.isDirectory()) {
                        outFile.mkdirs();
                    } else {
                        File parent = outFile.getParentFile();
                        if (parent != null && !parent.exists()) {
                            parent.mkdirs();
                        }
                        try (FileOutputStream fos = new FileOutputStream(outFile)) {
                            int len;
                            while ((len = zis.read(buf)) > 0) {
                                fos.write(buf, 0, len);
                            }
                        }
                    }
                    zis.closeEntry();
                }
            }

            // 2. Parse and validate manifest.json
            File manifestFile = new File(stagingDir, MANIFEST_FILE_NAME);
            if (!manifestFile.isFile()) {
                return new InstallResult(false, "", "", "Gói thiếu tệp manifest.json hợp lệ");
            }
            String manifestText = readTextFile(manifestFile);
            String bundleId = sanitizeId(extractJsonString(manifestText, "bundle_id", ""));
            String displayName = extractJsonString(manifestText, "display_name", bundleId);
            if (bundleId.isEmpty() || BUILTIN_BUNDLE_ID.equals(bundleId)) {
                return new InstallResult(false, "", "", "Mã bundle_id trong manifest.json không hợp lệ");
            }

            // 3. Verify SHA-256 of EVERY declared artifact
            Map<String, String[]> artifacts = parseArtifacts(manifestText);
            if (artifacts.isEmpty()) {
                return new InstallResult(false, bundleId, displayName, "manifest.json không khai báo tệp thành phần");
            }
            for (Map.Entry<String, String[]> e : artifacts.entrySet()) {
                String k = e.getKey();
                String relPath = e.getValue()[0].replace('\\', '/');
                String expectedSha = e.getValue()[1].trim().toLowerCase(Locale.ROOT);
                if (relPath.isEmpty() || expectedSha.length() != 64) {
                    return new InstallResult(false, bundleId, displayName, "Thiếu đường dẫn hoặc SHA-256 cho " + k);
                }
                File targetFile = new File(stagingDir, relPath);
                if (!targetFile.isFile() || !targetFile.getCanonicalPath().startsWith(canonicalStaging)) {
                    return new InstallResult(false, bundleId, displayName, "Thiếu tệp thành phần: " + relPath);
                }
                String actualSha = computeSha256(targetFile);
                if (!expectedSha.equals(actualSha)) {
                    return new InstallResult(
                            false,
                            bundleId,
                            displayName,
                            "Sai mã toàn vẹn SHA-256 tại " + relPath + " · gói có thể bị hỏng"
                    );
                }
            }

            // 4. Atomic promote to bundlesRoot/<bundle_id>
            File finalDir = new File(bundlesRoot, bundleId);
            if (finalDir.exists()) {
                deleteRecursive(finalDir);
            }
            if (!stagingDir.renameTo(finalDir)) {
                return new InstallResult(false, bundleId, displayName, "Không thể chuyển gói vào thư mục lưu trữ");
            }
            stagingDir = null;
            return new InstallResult(true, bundleId, displayName, "Đã cài đặt và xác thực SHA-256 thành công");
        } catch (Exception e) {
            return new InstallResult(false, "", "", "Lỗi cài đặt gói: " + e.getMessage());
        } finally {
            if (stagingDir != null && stagingDir.exists()) {
                deleteRecursive(stagingDir);
            }
        }
    }

    public static String scanLocalBundleZipsJson(Context context) {
        List<File> searchDirs = new ArrayList<>();
        try {
            File dl = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            if (dl != null) {
                searchDirs.add(new File(dl, "LoiBan/bundles"));
                searchDirs.add(new File(dl, "LoiBan"));
                searchDirs.add(dl);
            }
        } catch (Exception ignored) {
        }
        File extFiles = context.getExternalFilesDir(null);
        if (extFiles != null) {
            searchDirs.add(new File(extFiles, "bundles"));
        }

        List<String> seenPaths = new ArrayList<>();
        StringBuilder sb = new StringBuilder("[");
        boolean first = true;
        for (File dir : searchDirs) {
            if (dir == null || !dir.isDirectory()) continue;
            File[] files = dir.listFiles();
            if (files == null) continue;
            Arrays.sort(files);
            for (File f : files) {
                if (!f.isFile()) continue;
                String lower = f.getName().toLowerCase(Locale.ROOT);
                if (!lower.endsWith(".zip")) continue;
                if (!lower.contains("bundle") && !lower.contains("hmn_") && !lower.contains("loiban") && !lower.contains("small23m")) {
                    continue;
                }
                String abs = f.getAbsolutePath();
                if (seenPaths.contains(abs)) continue;
                seenPaths.add(abs);
                double mb = Math.round(f.length() * 100.0 / (1024.0 * 1024.0)) / 100.0;
                if (!first) sb.append(',');
                first = false;
                sb.append("{\"name\":").append(jsonString(f.getName()))
                        .append(",\"path\":").append(jsonString(abs))
                        .append(",\"size_mb\":").append(String.format(Locale.ROOT, "%.2f", mb))
                        .append('}');
            }
        }
        sb.append(']');
        return sb.toString();
    }

    public static String getBundlesStatusJson(Context context) {
        return getBundlesStatusJson(getBundlesRoot(context));
    }

    public static String getBundlesStatusJson(File bundlesRoot) {
        String activeId = getActiveBundleId(bundlesRoot);
        StringBuilder items = new StringBuilder("[");
        items.append("{")
                .append("\"bundle_id\":").append(jsonString(BUILTIN_BUNDLE_ID))
                .append(",\"display_name\":").append(jsonString("Tiếng Mông · Bản tích hợp sẵn"))
                .append(",\"language_family\":").append(jsonString("hmong_mien"))
                .append(",\"version\":").append(jsonString("built-in"))
                .append(",\"size_mb\":131.30")
                .append(",\"builtin\":true")
                .append(",\"verified\":true")
                .append(",\"active\":").append(BUILTIN_BUNDLE_ID.equals(activeId))
                .append('}');

        File[] children = bundlesRoot.listFiles();
        if (children != null) {
            Arrays.sort(children);
            for (File dir : children) {
                if (!dir.isDirectory() || dir.getName().startsWith(".")) continue;
                File mf = new File(dir, MANIFEST_FILE_NAME);
                if (!mf.isFile()) continue;
                try {
                    String m = readTextFile(mf);
                    String bid = extractJsonString(m, "bundle_id", dir.getName());
                    String disp = extractJsonString(m, "display_name", bid);
                    String fam = extractJsonString(m, "language_family", "");
                    String ver = extractJsonString(m, "version", "1.0.0");
                    double defMb = Math.round(dirSizeBytes(dir) * 100.0 / (1024.0 * 1024.0)) / 100.0;
                    double mb = extractJsonDouble(m, "total_mb", defMb);
                    items.append(",{")
                            .append("\"bundle_id\":").append(jsonString(bid))
                            .append(",\"display_name\":").append(jsonString(disp))
                            .append(",\"language_family\":").append(jsonString(fam))
                            .append(",\"version\":").append(jsonString(ver))
                            .append(",\"size_mb\":").append(String.format(Locale.ROOT, "%.2f", mb))
                            .append(",\"builtin\":false")
                            .append(",\"verified\":true")
                            .append(",\"active\":").append(bid.equals(activeId))
                            .append('}');
                } catch (Exception ignored) {
                }
            }
        }
        items.append(']');

        return "{"
                + "\"active_bundle_id\":" + jsonString(activeId)
                + ",\"installed\":" + items
                + ",\"core_nmt\":" + jsonString("Hy-MT3-1.8B · Q5_K_M · 1,21 GB")
                + ",\"base_vi_asr\":" + jsonString("Streaming Zipformer Việt · 6.000h")
                + "}";
    }

    public static String computeSha256(File file) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] buf = new byte[16384];
        try (FileInputStream in = new FileInputStream(file)) {
            int n;
            while ((n = in.read(buf)) > 0) {
                md.update(buf, 0, n);
            }
        }
        byte[] digest = md.digest();
        StringBuilder sb = new StringBuilder(64);
        for (byte b : digest) {
            sb.append(String.format(Locale.ROOT, "%02x", b & 0xff));
        }
        return sb.toString();
    }

    private static Map<String, String[]> parseArtifacts(String manifestText) {
        Map<String, String[]> out = new LinkedHashMap<>();
        int idx = manifestText.indexOf("\"artifacts\"");
        if (idx < 0) return out;
        int braceStart = manifestText.indexOf('{', idx);
        if (braceStart < 0) return out;
        int depth = 0;
        int braceEnd = -1;
        for (int i = braceStart; i < manifestText.length(); i++) {
            char c = manifestText.charAt(i);
            if (c == '{') depth++;
            else if (c == '}') {
                depth--;
                if (depth == 0) {
                    braceEnd = i;
                    break;
                }
            }
        }
        if (braceEnd <= braceStart) return out;
        String block = manifestText.substring(braceStart + 1, braceEnd);
        Matcher m = ARTIFACT_ENTRY_PATTERN.matcher(block);
        while (m.find()) {
            String key = m.group(1);
            String body = m.group(2);
            String path = extractJsonString(body, "path", "");
            String sha = extractJsonString(body, "sha256", "");
            out.put(key, new String[]{path, sha});
        }
        return out;
    }

    private static String extractJsonString(String json, String key, String fallback) {
        Pattern p = Pattern.compile("\"" + Pattern.quote(key) + "\"\\s*:\\s*\"((?:\\\\.|[^\"\\\\])*)\"");
        Matcher m = p.matcher(json);
        if (!m.find()) return fallback;
        return m.group(1)
                .replace("\\\"", "\"")
                .replace("\\\\", "\\")
                .replace("\\/", "/");
    }

    private static double extractJsonDouble(String json, String key, double fallback) {
        Pattern p = Pattern.compile("\"" + Pattern.quote(key) + "\"\\s*:\\s*(-?\\d+(?:\\.\\d+)?)");
        Matcher m = p.matcher(json);
        if (!m.find()) return fallback;
        try {
            return Double.parseDouble(m.group(1));
        } catch (Exception e) {
            return fallback;
        }
    }

    private static String jsonString(String s) {
        if (s == null) return "\"\"";
        StringBuilder sb = new StringBuilder(s.length() + 4);
        sb.append('"');
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '"') sb.append("\\\"");
            else if (c == '\\') sb.append("\\\\");
            else if (c == '\n') sb.append("\\n");
            else if (c == '\r') sb.append("\\r");
            else if (c == '\t') sb.append("\\t");
            else sb.append(c);
        }
        sb.append('"');
        return sb.toString();
    }

    private static String sanitizeId(String raw) {
        return raw.replaceAll("[^A-Za-z0-9_\\-]", "");
    }

    private static String readTextFile(File file) throws IOException {
        byte[] data = new byte[(int) file.length()];
        try (FileInputStream fis = new FileInputStream(file)) {
            int offset = 0;
            while (offset < data.length) {
                int r = fis.read(data, offset, data.length - offset);
                if (r < 0) break;
                offset += r;
            }
        }
        return new String(data, StandardCharsets.UTF_8);
    }

    private static long dirSizeBytes(File dir) {
        long total = 0L;
        File[] files = dir.listFiles();
        if (files == null) return 0L;
        for (File f : files) {
            total += f.isDirectory() ? dirSizeBytes(f) : f.length();
        }
        return total;
    }

    private static boolean deleteRecursive(File target) {
        if (target == null || !target.exists()) return true;
        if (target.isDirectory()) {
            File[] children = target.listFiles();
            if (children != null) {
                for (File c : children) {
                    deleteRecursive(c);
                }
            }
        }
        return target.delete();
    }
}
