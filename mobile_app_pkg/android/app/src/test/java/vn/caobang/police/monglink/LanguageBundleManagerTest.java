package vn.caobang.police.monglink;

import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

public class LanguageBundleManagerTest {

    @Rule
    public TemporaryFolder tmp = new TemporaryFolder();

    private static String sha256(byte[] data) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] d = md.digest(data);
        StringBuilder sb = new StringBuilder(64);
        for (byte b : d) sb.append(String.format(Locale.ROOT, "%02x", b & 0xff));
        return sb.toString();
    }

    private File buildBundleZip(String name, String bundleId, boolean corruptHash, boolean zipSlip) throws Exception {
        File zip = tmp.newFile(name);
        byte[] encBytes = "fake-encoder-int8-onnx".getBytes(StandardCharsets.UTF_8);
        byte[] ttsBytes = "fake-piper-vits-onnx".getBytes(StandardCharsets.UTF_8);

        String encHash = corruptHash ? "0000000000000000000000000000000000000000000000000000000000000000" : sha256(encBytes);
        String ttsHash = sha256(ttsBytes);

        String manifest = "{"
                + "\"bundle_id\":\"" + bundleId + "\","
                + "\"display_name\":\"Tiếng Mông · Gói nhẹ Small 23M\","
                + "\"language_family\":\"hmong_mien\","
                + "\"version\":\"1.0.0\","
                + "\"total_mb\":74.7,"
                + "\"artifacts\":{"
                + "  \"asr_encoder\":{\"path\":\"asr/encoder.int8.onnx\",\"sha256\":\"" + encHash + "\",\"bytes\":" + encBytes.length + "},"
                + "  \"tts_model\":{\"path\":\"tts/voice.onnx\",\"sha256\":\"" + ttsHash + "\",\"bytes\":" + ttsBytes.length + "}"
                + "}"
                + "}";

        try (ZipOutputStream zos = new ZipOutputStream(new FileOutputStream(zip))) {
            if (zipSlip) {
                zos.putNextEntry(new ZipEntry("../../evil.txt"));
                zos.write("pwned".getBytes(StandardCharsets.UTF_8));
                zos.closeEntry();
            }
            zos.putNextEntry(new ZipEntry("manifest.json"));
            zos.write(manifest.getBytes(StandardCharsets.UTF_8));
            zos.closeEntry();

            zos.putNextEntry(new ZipEntry("asr/encoder.int8.onnx"));
            zos.write(encBytes);
            zos.closeEntry();

            zos.putNextEntry(new ZipEntry("tts/voice.onnx"));
            zos.write(ttsBytes);
            zos.closeEntry();
        }
        return zip;
    }

    @Test
    public void installValidBundleVerifySha256ActivateAndDelete() throws Exception {
        File bundlesRoot = tmp.newFolder("bundles");
        File zip = buildBundleZip("hmn_small_v1.zip", "hmn_vn_small23m", false, false);

        LanguageBundleManager.InstallResult res = LanguageBundleManager.installBundleFromZip(bundlesRoot, zip);
        assertTrue("Expected valid bundle install to succeed: " + res.message, res.ok);
        assertEquals("hmn_vn_small23m", res.bundleId);

        assertEquals(LanguageBundleManager.BUILTIN_BUNDLE_ID, LanguageBundleManager.getActiveBundleId(bundlesRoot));
        assertTrue(LanguageBundleManager.setActiveBundleId(bundlesRoot, "hmn_vn_small23m"));
        assertEquals("hmn_vn_small23m", LanguageBundleManager.getActiveBundleId(bundlesRoot));

        String json = LanguageBundleManager.getBundlesStatusJson(bundlesRoot);
        assertTrue(json.contains("\"active_bundle_id\":\"hmn_vn_small23m\""));
        assertTrue(json.contains("\"bundle_id\":\"hmn_vn_builtin\""));

        File asrDir = LanguageBundleManager.resolveActiveSubdir(bundlesRoot, "asr", "encoder.int8.onnx");
        File ttsDir = LanguageBundleManager.resolveActiveSubdir(bundlesRoot, "tts", "voice.onnx");
        assertNotNull(asrDir);
        assertNotNull(ttsDir);

        assertTrue(LanguageBundleManager.deleteBundle(bundlesRoot, "hmn_vn_small23m"));
        assertEquals(LanguageBundleManager.BUILTIN_BUNDLE_ID, LanguageBundleManager.getActiveBundleId(bundlesRoot));
        assertNull(LanguageBundleManager.resolveActiveSubdir(bundlesRoot, "asr", "encoder.int8.onnx"));
    }

    @Test
    public void rejectCorruptSha256AndCleanStaging() throws Exception {
        File bundlesRoot = tmp.newFolder("bundles_corrupt");
        File zip = buildBundleZip("corrupt.zip", "hmn_corrupt", true, false);

        LanguageBundleManager.InstallResult res = LanguageBundleManager.installBundleFromZip(bundlesRoot, zip);
        assertFalse(res.ok);
        assertTrue(res.message.contains("SHA-256"));
        assertFalse(new File(bundlesRoot, "hmn_corrupt").exists());
        File[] leftovers = bundlesRoot.listFiles();
        assertTrue(leftovers == null || leftovers.length == 0);
    }

    @Test
    public void rejectZipSlipTraversalAttack() throws Exception {
        File bundlesRoot = tmp.newFolder("bundles_slip");
        File zip = buildBundleZip("slip.zip", "hmn_slip", false, true);

        LanguageBundleManager.InstallResult res = LanguageBundleManager.installBundleFromZip(bundlesRoot, zip);
        assertFalse(res.ok);
        assertFalse(new File(bundlesRoot, "hmn_slip").exists());
    }
}
