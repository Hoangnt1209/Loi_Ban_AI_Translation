package vn.caobang.police.monglink;

import android.content.Context;
import android.os.Environment;
import android.util.Log;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class LlamaEngineManager {
    private static final String TAG = "LlamaEngineManager";
    private static final String BUNDLED_MODEL_ASSET = "models/hmong-qwen2.5-1.5b-q4_k_m.gguf";
    private static final String EXTRACTED_MODEL_NAME = "hmong-qwen2.5-1.5b-q4_k_m.gguf";

    private static Process serverProcess = null;
    private static boolean isStarting = false;
    public static volatile String statusMessage = "Chưa khởi động";
    public static volatile String detectedModelPath = "";
    public static volatile boolean isRunning = false;
    public static volatile boolean hasError = false;

    public static synchronized void initAndStart(final Context context) {
        if (serverProcess != null && isPortOpen("127.0.0.1", 8080)) {
            isRunning = true;
            statusMessage = "Đang chạy (Port 8080) - " + (detectedModelPath.isEmpty() ? "Llama-3.2-1B" : new File(detectedModelPath).getName());
            return;
        }
        if (isStarting) {
            return;
        }
        isStarting = true;
        statusMessage = "Đang kiểm tra binaries và quét file model...";

        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    // 1. Tìm native binary libllama-server.so trong nativeLibraryDir (chuẩn SELinux Android)
                    String nativeDir = context.getApplicationInfo().nativeLibraryDir;
                    File serverBin = new File(nativeDir, "libllama-server.so");

                    if (!serverBin.exists() || serverBin.length() == 0) {
                        File engineDir = new File(context.getFilesDir(), "llama_engine");
                        File fallbackBin = new File(engineDir, "llama-server");
                        if (fallbackBin.exists() && fallbackBin.length() > 0) {
                            serverBin = fallbackBin;
                            nativeDir = engineDir.getAbsolutePath();
                        } else {
                            Log.w(TAG, "[!] Không tìm thấy libllama-server.so trong nativeLibraryDir: " + nativeDir);
                        }
                    } else {
                        Log.i(TAG, "[✓] Đã tìm thấy Native Binary được cấp quyền SELinux: " + serverBin.getAbsolutePath());
                    }

                    // 2. Kiểm tra xem port 8080 đã có service nào chạy chưa
                    if (isPortOpen("127.0.0.1", 8080)) {
                        isRunning = true;
                        statusMessage = "Đang chạy (Port 8080) - Đã kết nối";
                        Log.i(TAG, "[✓] " + statusMessage);
                        isStarting = false;
                        return;
                    }

                    // 3. Tìm file Model GGUF: ưu tiên bundled trong APK, rồi mới quét thư mục Download
                    File modelFile = null;
                    final long MIN_MODEL_SIZE = 900000000L; // ~900 MB minimum valid size

                    // 3a. Kiểm tra model đã giải nén từ assets lần trước chưa (phải nguyên vẹn)
                    File modelsDir = new File(context.getFilesDir(), "models");
                    File legacyModel = new File(modelsDir, "monglink_llama_1b_q8_0.gguf");
                    if (legacyModel.exists() && legacyModel.delete()) {
                        Log.i(TAG, "Removed replaced legacy Llama model from app storage.");
                    }
                    File extractedModel = new File(modelsDir, EXTRACTED_MODEL_NAME);

                    if (extractedModel.exists()) {
                        if (extractedModel.length() >= MIN_MODEL_SIZE) {
                            modelFile = extractedModel;
                            Log.i(TAG, "[✓] Dùng model đã giải nén nguyên vẹn: " + extractedModel.getAbsolutePath() + " (" + (extractedModel.length() / (1024 * 1024)) + " MB)");
                        } else {
                            Log.w(TAG, "[!] Phát hiện file model bị gián đoạn/lỗi kích thước (" + extractedModel.length() + " bytes). Đang xóa để trích xuất lại...");
                            extractedModel.delete();
                        }
                    }

                    // 3b. Nếu chưa giải nén hoặc file cũ bị lỗi, giải nén nguyên tử từ APK assets qua file .tmp
                    if (modelFile == null) {
                        statusMessage = "Đang giải nén model AI MôngLink từ APK (chỉ 1 lần đầu, ~1-2 phút)...";
                        Log.i(TAG, "[*] " + statusMessage);

                        File tempModel = new File(modelsDir, EXTRACTED_MODEL_NAME + ".tmp");
                        try {
                            if (!modelsDir.exists()) {
                                modelsDir.mkdirs();
                            }
                            if (tempModel.exists()) {
                                tempModel.delete();
                            }

                            // Thử dùng AssetFileDescriptor và FileChannel transferTo để zero-copy siêu tốc
                            boolean fastCopied = false;
                            try {
                                android.content.res.AssetFileDescriptor afd = context.getAssets().openFd(BUNDLED_MODEL_ASSET);
                                java.io.FileInputStream fis = afd.createInputStream();
                                java.nio.channels.FileChannel inChannel = fis.getChannel();
                                java.io.FileOutputStream fos = new java.io.FileOutputStream(tempModel);
                                java.nio.channels.FileChannel outChannel = fos.getChannel();
                                long length = afd.getLength();
                                long transferred = 0;
                                while (transferred < length) {
                                    long count = inChannel.transferTo(transferred, Math.min(32 * 1024 * 1024, length - transferred), outChannel);
                                    if (count <= 0) break;
                                    transferred += count;
                                    long mb = transferred / (1024 * 1024);
                                    statusMessage = "Đang giải nén model AI (" + mb + " MB / 940 MB)...";
                                }
                                fos.flush();
                                fos.close();
                                fis.close();
                                afd.close();
                                fastCopied = (tempModel.length() >= MIN_MODEL_SIZE);
                                if (fastCopied) {
                                    Log.i(TAG, "[✓] Zero-copy transferTo thành công!");
                                }
                            } catch (Exception exFd) {
                                Log.i(TAG, "[*] openFd không khả dụng, dùng Stream buffer 1MB: " + exFd.getMessage());
                            }

                            if (!fastCopied) {
                                InputStream assetStream = context.getAssets().open(BUNDLED_MODEL_ASSET);
                                FileOutputStream fos = new FileOutputStream(tempModel);
                                byte[] buffer = new byte[1048576]; // 1MB buffer siêu tốc (thay vì 64KB)
                                int bytesRead;
                                long totalCopied = 0;
                                while ((bytesRead = assetStream.read(buffer)) != -1) {
                                    fos.write(buffer, 0, bytesRead);
                                    totalCopied += bytesRead;
                                    if (totalCopied % (32 * 1024 * 1024) < 1048576) {
                                        long mb = totalCopied / (1024 * 1024);
                                        statusMessage = "Đang giải nén model AI (" + mb + " MB / 940 MB)...";
                                    }
                                }
                                fos.flush();
                                fos.close();
                                assetStream.close();
                            }

                            if (tempModel.exists() && tempModel.length() >= MIN_MODEL_SIZE) {
                                if (extractedModel.exists()) {
                                    extractedModel.delete();
                                }
                                if (tempModel.renameTo(extractedModel)) {
                                    modelFile = extractedModel;
                                    Log.i(TAG, "[✓] Giải nén model bundled thành công và hoàn tất nguyên tử: " + extractedModel.getAbsolutePath());
                                } else {
                                    Log.w(TAG, "[!] Không thể đổi tên file .tmp, dùng trực tiếp tempModel");
                                    modelFile = tempModel;
                                }
                            } else {
                                Log.e(TAG, "[!] Kích thước file giải nén không đạt chuẩn (" + (tempModel.exists() ? tempModel.length() : 0) + " bytes)");
                                tempModel.delete();
                            }
                        } catch (Exception assetEx) {
                            Log.w(TAG, "[!] Không thể giải nén model từ APK assets: " + assetEx.getMessage(), assetEx);
                            if (tempModel.exists()) {
                                tempModel.delete();
                            }
                        }
                    }

                    // 3c. Fallback: quét thư mục Download trên máy
                    if (modelFile == null) {
                        statusMessage = "Đang quét tìm file .gguf trong thư mục Download...";
                        modelFile = scanForModelFile(context);
                    }

                    if (modelFile == null || !modelFile.exists()) {
                        statusMessage = "Chưa tìm thấy model Qwen. Vui lòng chép file \"hmong-qwen2.5-1.5b-q4_k_m.gguf\" vào thư mục Download.";
                        Log.w(TAG, "[!] " + statusMessage);
                        isStarting = false;
                        return;
                    }

                    detectedModelPath = modelFile.getAbsolutePath();
                    statusMessage = "Đang nạp mô hình vào bộ nhớ RAM...";
                    Log.i(TAG, "[*] " + statusMessage + " (" + modelFile.getName() + ")");

                    ProcessBuilder pb = new ProcessBuilder(
                            serverBin.getAbsolutePath(),
                            "-m", modelFile.getAbsolutePath(),
                            "--host", "127.0.0.1",
                            "--port", "8080",
                            "-c", "1024",
                            "-t", "4",
                            "--n-predict", "128"
                    );

                    String cleanNativeDir = new File(nativeDir).getAbsolutePath().replace('\\', '/');
                    serverBin.setExecutable(true);
                    pb.directory(context.getFilesDir());
                    Map<String, String> env = pb.environment();
                    String existingLd = env.get("LD_LIBRARY_PATH");
                    if (existingLd != null && !existingLd.isEmpty()) {
                        env.put("LD_LIBRARY_PATH", cleanNativeDir + ":" + existingLd);
                    } else {
                        env.put("LD_LIBRARY_PATH", cleanNativeDir + ":/system/lib64:/vendor/lib64");
                    }
                    pb.redirectErrorStream(true);

                    serverProcess = pb.start();

                    // Chờ kiểm tra port 8080 mở (tối đa 30s)
                    for (int i = 0; i < 60; i++) {
                        try {
                            int exitCode = serverProcess.exitValue();
                            statusMessage = "Lỗi khởi động llama-server (exit code: " + exitCode + ")";
                            Log.e(TAG, "[!] Server process đã thoát sớm với exit code: " + exitCode);
                            hasError = true;
                            break;
                        } catch (IllegalThreadStateException ignored) {
                            // Process vẫn đang chạy bình thường
                        }

                        Thread.sleep(500);
                        if (isPortOpen("127.0.0.1", 8080)) {
                            isRunning = true;
                            statusMessage = "READY";
                            Log.i(TAG, "[✓] AI MôngLink port 8080 đã mở và sẵn sàng!");
                            break;
                        } else if (i % 2 == 0) {
                            statusMessage = "Đang nạp AI vào RAM (" + (i / 2 + 1) + "s)...";
                        }
                    }

                    // Đọc log ngầm từ stdout
                    InputStream is = serverProcess.getInputStream();
                    byte[] buffer = new byte[1024];
                    int len;
                    while ((len = is.read(buffer)) != -1) {
                        String logLine = new String(buffer, 0, len);
                        Log.d("LlamaServer", logLine);
                    }

                } catch (Exception e) {
                    hasError = true;
                    statusMessage = "Lỗi khởi động: " + e.getMessage();
                    Log.e(TAG, "[!] " + statusMessage, e);
                } finally {
                    isStarting = false;
                }
            }
        }).start();
    }

    public static synchronized void stop() {
        if (serverProcess != null) {
            try {
                serverProcess.destroy();
                serverProcess = null;
                isRunning = false;
                statusMessage = "Đã dừng";
                Log.i(TAG, "[✓] Đã tắt Llama Server process.");
            } catch (Exception e) {
                Log.e(TAG, "Lỗi khi dừng server:", e);
            }
        }
    }

    public static File scanForModelFile(Context context) {
        // Danh sách các thư mục có thể chứa model
        File[] candidateDirs = new File[]{
                Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                new File("/sdcard/Download"),
                new File("/storage/emulated/0/Download"),
                context.getExternalFilesDir(null),
                context.getFilesDir()
        };

        // 1. Quét tìm theo tên ưu tiên
        String[] preferredNames = new String[]{
                "hmong-qwen2.5-1.5b-q4_k_m.gguf",
                "monglink_1b.gguf",
                "monglink.gguf"
        };

        for (File dir : candidateDirs) {
            if (dir != null && dir.exists() && dir.canRead()) {
                for (String name : preferredNames) {
                    File target = new File(dir, name);
                    if (target.exists() && target.length() > 50000000) { // > 50MB
                        Log.i(TAG, "[✓] Tìm thấy model theo tên ưu tiên: " + target.getAbsolutePath());
                        return target;
                    }
                }
            }
        }

        // 2. Quét tìm bất kỳ file nào có đuôi .gguf và dung lượng > 50MB
        for (File dir : candidateDirs) {
            if (dir != null && dir.exists() && dir.canRead()) {
                File[] files = dir.listFiles();
                if (files != null) {
                    for (File f : files) {
                        if (f.isFile() && f.getName().toLowerCase().endsWith(".gguf") && f.length() > 50000000) {
                            Log.i(TAG, "[✓] Tìm thấy file GGUF trong thư mục: " + f.getAbsolutePath());
                            return f;
                        }
                    }
                }
            }
        }

        return null;
    }

    public static boolean isPortOpen(String host, int port) {
        try {
            Socket socket = new Socket();
            socket.connect(new InetSocketAddress(host, port), 350);
            socket.close();
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    private static void extractZipAsset(Context context, String assetName, File destDir) throws Exception {
        if (!destDir.exists()) {
            destDir.mkdirs();
        }

        InputStream is = context.getAssets().open(assetName);
        ZipInputStream zis = new ZipInputStream(is);
        ZipEntry ze;

        byte[] buffer = new byte[8192];
        while ((ze = zis.getNextEntry()) != null) {
            File outFile = new File(destDir, ze.getName());
            if (ze.isDirectory()) {
                outFile.mkdirs();
            } else {
                outFile.getParentFile().mkdirs();
                FileOutputStream fos = new FileOutputStream(outFile);
                int count;
                while ((count = zis.read(buffer)) != -1) {
                    fos.write(buffer, 0, count);
                }
                fos.close();
            }
            outFile.setReadable(true, false);
            outFile.setExecutable(true, false);
            zis.closeEntry();
        }
        zis.close();
        is.close();
    }

    private static void makeExecutable(File dir) {
        if (dir == null || !dir.exists()) return;
        File[] files = dir.listFiles();
        if (files != null) {
            for (File f : files) {
                f.setReadable(true, false);
                f.setExecutable(true, false);
                if (f.isDirectory()) {
                    makeExecutable(f);
                }
            }
        }
    }
}
