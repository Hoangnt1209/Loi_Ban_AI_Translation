package vn.caobang.police.monglink;

import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.os.Environment;
import android.util.Log;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class LlamaEngineManager {
    private static final String TAG = "LlamaEngineManager";
    private static final String ROLE_MODEL = "hmong-sailor2-1b-attention-merge-q8_0.gguf";
    private static final String ROLE_ADAPTER = "hmong-sailor2-1b-family-lora-126-f16.gguf";
    private static final String[] BUNDLED_MODEL_CANDIDATES = new String[]{
            "models/hmong-hy-mt3-1.8b-v44_wise52-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v43_wise50-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v42_wise48-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v41_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v40_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v39_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v38_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v37_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v37_wise55_q5km.gguf",
            "models/hmong-hy-mt3-1.8b-v36_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v35_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v34_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v33_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v32_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v31_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v30f_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v30e_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v30d_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v30c_wise55-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v30_wise45-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v29_lin30_ultra-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v28_v23_lin35_lora-imatrix-q5_k_m.gguf",
            "models/hmong-hy-mt3-1.8b-v23-blackwell-imatrix-q4_k_m.gguf",
            "models/hmong-hy-mt1.5-1.8b-v22_5-zerop0-imatrix-q4_k_m.gguf",
            "models/hmong-hy-mt1.5-1.8b-v22-apex-imatrix-q4_k_m.gguf",
            "models/hmong-hy-mt1.5-1.8b-v21-platinum-imatrix-q4_k_m.gguf",
            "models/hmong-hy-mt1.5-1.8b-v20-hackathon-master-imatrix-q4_k_m.gguf",
            "models/hmong-sailor2-1b-v8.1a-soup-q8_0.gguf",
            "models/hmong-sailor2-1b-v8.1d-soup-q8_0.gguf",
            "models/hmong-sailor2-1b-v8-q8_0.gguf",
            "models/hmong-sailor2-1b-v7.1b-soup-q8_0.gguf",
            "models/hmong-sailor2-1b-v7.1a-soup-q8_0.gguf",
            "models/hmong-sailor2-1b-v7-q8_0.gguf",
            "models/hmong-sailor2-1b-v6.1c-soup-q8_0.gguf",
            "models/hmong-sailor2-1b-v6-q8_0.gguf",
            "models/hmong-sailor2-1b-v5.3-q8_0.gguf",
            "models/hmong-sailor2-1b-v5.2-q8_0.gguf",
            "models/hmong-sailor2-1b-v5.1-q8_0.gguf",
            "models/hmong-sailor2-1b-v5-q8_0.gguf",
            "models/hmong-sailor2-1b-v4.1-q8_0.gguf",
            "models/hmong-sailor2-1b-v4-q8_0.gguf",
            "models/hmong-sailor2-1b-attention-merge-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.7-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.6-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.5-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.4-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.3-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.2-q8_0.gguf",
            "models/hmong-sailor2-1b-v3.1-q8_0.gguf",
            "models/hmong-sailor2-1b-v3-q8_0.gguf",
            "models/hmong-sailor2-1b-v3-q4_k_m.gguf",
            "models/hmong-sailor2-1b-v2.1-q4_k_m.gguf",
            "models/hmong-sailor2-1b-q4_k_m.gguf",
            "models/hmong-qwen2.5-1.5b-q4_k_m.gguf"
    };
    private static final long MIN_MODEL_SIZE = 500000000L; // ~500 MB minimum valid size (Sailor2-1B Q4_K_M ~704 MB)
    private static final int SERVER_PORT = 8080;
    private static final int STARTUP_POLLS = 300;

    private static final class CpuTopology {
        final int totalCpus;
        final int decodeThreads;
        final int batchThreads;
        final String decodeMaskHex;
        final String batchMaskHex;

        CpuTopology(int totalCpus, int decodeThreads, int batchThreads, String decodeMaskHex, String batchMaskHex) {
            this.totalCpus = totalCpus;
            this.decodeThreads = decodeThreads;
            this.batchThreads = batchThreads;
            this.decodeMaskHex = decodeMaskHex;
            this.batchMaskHex = batchMaskHex;
        }
    }

    private static Process serverProcess = null;
    private static volatile Thread serverThread;
    public static volatile String statusMessage = "Chưa khởi động";
    public static volatile int loadProgress = 0;
    public static volatile String detectedModelPath = "";
    public static volatile boolean isRunning = false;
    public static volatile boolean hasError = false;
    public static volatile boolean roleAdapterReady = false;
    public static volatile boolean dialogueAdapterReady = false;
    public static volatile boolean forwardAdapterReady = false;

    public static synchronized void initAndStart(final Context context) {
        if (serverThread != null || isRunning) {
            return;
        }
        hasError = false;
        loadProgress = 5;
        roleAdapterReady = false;
        dialogueAdapterReady = false;
        forwardAdapterReady = false;
        statusMessage = "Đang kiểm tra binaries và quét file model...";

        serverThread = new Thread(new Runnable() {
            @Override
            public void run() {
                Process process = null;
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

                    if (isServerHealthy(SERVER_PORT)) {
                        synchronized (LlamaEngineManager.class) {
                            if (Thread.currentThread() != serverThread) return;
                            isRunning = true;
                            statusMessage = "READY";
                        }
                        return;
                    }

                    // 3. Tìm file Model GGUF: ưu tiên bundled trong APK, rồi mới quét thư mục Download
                    File modelFile = null;
                    File modelsDir = new File(context.getFilesDir(), "models");
                    String[] supersededLegacyModels = new String[]{
                            "monglink_llama_1b_q8_0.gguf",
                            "hmong-qwen2.5-1.5b-q4_k_m.gguf"
                    };

                    // Xác định asset GGUF bundled mới nhất có trong APK (ưu tiên danh sách chuẩn, dự phòng quét tự động assets/models/*.gguf)
                    String selectedAsset = null;
                    String selectedName = null;
                    for (String candidate : BUNDLED_MODEL_CANDIDATES) {
                        try {
                            InputStream probe = context.getAssets().open(candidate);
                            probe.close();
                            selectedAsset = candidate;
                            selectedName = new File(candidate).getName();
                            break;
                        } catch (Exception ignored) {
                        }
                    }
                    if (selectedAsset == null) {
                        try {
                            String[] bundledModels = context.getAssets().list("models");
                            if (bundledModels != null) {
                                for (String name : bundledModels) {
                                    if (name != null && name.toLowerCase().endsWith(".gguf")) {
                                        selectedAsset = "models/" + name;
                                        selectedName = name;
                                        Log.i(TAG, "[✓] Tự động phát hiện model GGUF trong APK assets: " + selectedAsset);
                                        break;
                                    }
                                }
                            }
                        } catch (Exception ignored) {
                        }
                    }
                    if (selectedAsset == null) {
                        selectedAsset = BUNDLED_MODEL_CANDIDATES[0];
                        selectedName = new File(selectedAsset).getName();
                    }
                    // Dọn sạch các bản GGUF cũ trong bộ nhớ trong để không tốn 1.2GB dung lượng mỗi lần nâng cấp APK
                    if (modelsDir.isDirectory()) {
                        File[] existingFiles = modelsDir.listFiles();
                        if (existingFiles != null) {
                            for (File oldFile : existingFiles) {
                                if (oldFile.isFile() && oldFile.getName().toLowerCase().endsWith(".gguf")
                                        && !oldFile.getName().equals(selectedName)) {
                                    if (oldFile.delete()) {
                                        Log.i(TAG, "Removed superseded model from app storage: " + oldFile.getName());
                                    }
                                }
                            }
                        }
                    }
                    for (String legacyName : supersededLegacyModels) {
                        if (!legacyName.equals(selectedName)) {
                            File legacyModel = new File(modelsDir, legacyName);
                            if (legacyModel.exists() && legacyModel.delete()) {
                                Log.i(TAG, "Removed superseded legacy model from app storage: " + legacyName);
                            }
                        }
                    }

                    long expectedModelLength = -1L;
                    try (AssetFileDescriptor descriptor = context.getAssets().openFd(selectedAsset)) {
                        expectedModelLength = descriptor.getLength();
                    } catch (IOException ignored) {
                        // Compressed or missing assets do not expose a file range.
                    }

                    File extractedModel = new File(modelsDir, selectedName);

                    if (extractedModel.exists()) {
                        if (isCompleteModel(extractedModel, expectedModelLength)) {
                            modelFile = extractedModel;
                            Log.i(TAG, "[✓] Dùng model đã giải nén nguyên vẹn: " + extractedModel.getAbsolutePath() + " (" + (extractedModel.length() / (1024 * 1024)) + " MB)");
                        } else {
                            Log.w(TAG, "[!] Tệp mô hình đã lưu không hợp lệ. Đang trích xuất lại.");
                            extractedModel.delete();
                        }
                    }

                    // 3b. Nếu chưa giải nén hoặc file cũ bị lỗi, giải nén nguyên tử từ APK assets qua file .tmp
                    if (modelFile == null) {
                        statusMessage = "Đang giải nén model AI Lời Bản từ APK (chỉ 1 lần đầu, ~1-2 phút)...";
                        Log.i(TAG, "[*] " + statusMessage);

                        File tempModel = new File(modelsDir, selectedName + ".tmp");
                        try {
                            if (!modelsDir.exists()) {
                                modelsDir.mkdirs();
                            }
                            if (tempModel.exists()) {
                                tempModel.delete();
                            }

                            // Thử dùng AssetFileDescriptor và FileChannel transferTo để zero-copy siêu tốc
                            boolean fastCopied = false;
                            try (AssetFileDescriptor afd = context.getAssets().openFd(selectedAsset);
                                 FileInputStream fis = afd.createInputStream();
                                 FileOutputStream fos = new FileOutputStream(tempModel)) {
                                long length = afd.getLength();
                                boolean copied = length >= MIN_MODEL_SIZE && copyAssetRange(
                                        fis.getChannel(), fos.getChannel(), afd.getStartOffset(), length);
                                fos.flush();
                                fastCopied = copied && isCompleteModel(tempModel, length);
                                if (fastCopied) {
                                    Log.i(TAG, "[✓] Zero-copy transferTo thành công!");
                                }
                            } catch (Exception exFd) {
                                Log.i(TAG, "[*] openFd không khả dụng, dùng Stream buffer 1MB: " + exFd.getMessage());
                            }

                            if (!fastCopied) {
                                InputStream assetStream = context.getAssets().open(selectedAsset);
                                FileOutputStream fos = new FileOutputStream(tempModel);
                                byte[] buffer = new byte[1048576]; // 1MB buffer siêu tốc (thay vì 64KB)
                                int bytesRead;
                                long totalCopied = 0;
                                while ((bytesRead = assetStream.read(buffer)) != -1) {
                                    fos.write(buffer, 0, bytesRead);
                                    totalCopied += bytesRead;
                                    if (totalCopied % (32 * 1024 * 1024) < 1048576) {
                                        long mb = totalCopied / (1024 * 1024);
                                        if (expectedModelLength > 0) {
                                            loadProgress = 10 + (int) Math.min(45, (totalCopied * 45L) / expectedModelLength);
                                        }
                                        statusMessage = "Đang giải nén model AI (" + mb + " MB)...";
                                    }
                                }
                                fos.flush();
                                fos.close();
                                assetStream.close();
                            }

                            if (isCompleteModel(tempModel, expectedModelLength)) {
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
                        statusMessage = "Chưa tìm thấy model GGUF. Vui lòng chép file \"" + selectedName + "\" vào thư mục Download.";
                        Log.w(TAG, "[!] " + statusMessage);
                        return;
                    }

                    detectedModelPath = modelFile.getAbsolutePath();
                    loadProgress = 60;
                    statusMessage = "Đang nạp mô hình vào bộ nhớ RAM...";
                    Log.i(TAG, "[*] " + statusMessage + " (" + modelFile.getName() + ")");

                    int cpus = Runtime.getRuntime().availableProcessors();
                    CpuTopology topo = detectCpuTopology(cpus);
                    Log.i(TAG, "[*] Pure ARMv9 Big-Core CPU: total=" + topo.totalCpus
                            + " -> decode=-t " + topo.decodeThreads + " mask=" + topo.decodeMaskHex
                            + ", batch=-tb " + topo.batchThreads + " mask=" + topo.batchMaskHex
                            + ", --poll 50, --flash-attn on");

                    ProcessBuilder pb = new ProcessBuilder(
                            buildServerCommand(serverBin, modelFile, topo)
                    );

                    String cleanNativeDir = new File(nativeDir).getAbsolutePath().replace('\\', '/');
                    serverBin.setExecutable(true);
                    pb.directory(context.getFilesDir());
                    Map<String, String> env = pb.environment();
                    env.put("GGML_BACKEND_SEARCH_PATH", cleanNativeDir);
                    String existingLd = env.get("LD_LIBRARY_PATH");
                    if (existingLd != null && !existingLd.isEmpty()) {
                        env.put("LD_LIBRARY_PATH", cleanNativeDir + ":" + existingLd);
                    } else {
                        env.put("LD_LIBRARY_PATH", cleanNativeDir + ":/system/lib64:/vendor/lib64");
                    }
                    pb.redirectErrorStream(true);

                    File roleAdapter = ROLE_MODEL.equals(modelFile.getName()) ? stageAdapter(context, "role", ROLE_ADAPTER) : null;
                    File dialogueAdapter = roleAdapter != null ? stageAdapter(context, "dialogue", null) : null;
                    File forwardAdapter = dialogueAdapter != null ? stageAdapter(context, "forward", null) : null;
                    int baseArgCount = pb.command().size();
                    appendAdapterArguments(pb.command(), roleAdapter, dialogueAdapter, forwardAdapter);
                    process = startServerProcess(pb);
                    if (process == null) return;

                    for (int i = 0; i < STARTUP_POLLS; i++) {
                        try {
                            int exitCode = process.exitValue();
                            if (roleAdapter != null) {
                                pb.command().subList(baseArgCount, pb.command().size()).clear();
                                if (forwardAdapter != null) {
                                    Log.w(TAG, "Forward adapter startup failed, retrying with the role and dialogue adapters");
                                    forwardAdapter = null;
                                } else if (dialogueAdapter != null) {
                                    Log.w(TAG, "Dialogue adapter startup failed, retrying with the role adapter");
                                    dialogueAdapter = null;
                                } else {
                                    Log.w(TAG, "Role adapter startup failed, retrying with the base model");
                                    roleAdapter = null;
                                }
                                appendAdapterArguments(pb.command(), roleAdapter, dialogueAdapter, forwardAdapter);
                                process = startServerProcess(pb);
                                if (process == null) return;
                                i = -1;
                                continue;
                            }
                            statusMessage = "Lỗi khởi động llama-server (exit code: " + exitCode + ")";
                            Log.e(TAG, "[!] Server process đã thoát sớm với exit code: " + exitCode);
                            hasError = true;
                            return;
                        } catch (IllegalThreadStateException ignored) {
                            // Process vẫn đang chạy bình thường
                        }

                        Thread.sleep(150);
                        if (isServerHealthy(SERVER_PORT)) {
                            loadProgress = 90;
                            statusMessage = "Đang làm nóng bộ nhớ đệm AI...";
                            Log.i(TAG, "LLM /health confirmed ready — running 1-token KV-cache warm-up before READY...");
                            warmUpSystemPrompt(SERVER_PORT);
                            Log.i(TAG, "[✓] LLM backend ACTIVE: ARMv9 Big-Core CPU (-t " + topo.decodeThreads
                                    + " mask=" + topo.decodeMaskHex + " -tb " + topo.batchThreads + " --poll 50 --no-warmup)");
                            synchronized (LlamaEngineManager.class) {
                                if (Thread.currentThread() != serverThread) return;
                                dialogueAdapterReady = dialogueAdapter != null;
                                forwardAdapterReady = forwardAdapter != null;
                                roleAdapterReady = roleAdapter != null;
                                loadProgress = 100;
                                statusMessage = "READY";
                                isRunning = true;
                            }
                            int exitCode = process.waitFor();
                            if (Thread.currentThread() == serverThread) {
                                statusMessage = "Bộ máy dịch đã dừng (mã " + exitCode + ")";
                                hasError = true;
                            }
                            return;
                        } else if (i % 6 == 0) {
                            loadProgress = Math.max(loadProgress, Math.min(86, 62 + (i / 3) * 2));
                            statusMessage = "Đang nạp AI vào RAM (" + (i * 150 / 1000 + 1) + "s)...";
                        }
                    }

                    statusMessage = "Quá thời gian nạp mô hình dịch ngoại tuyến";
                    hasError = true;
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                } catch (Exception e) {
                    if (Thread.currentThread() == serverThread) {
                        hasError = true;
                        statusMessage = "Lỗi khởi động: " + e.getMessage();
                        Log.e(TAG, "[!] " + statusMessage, e);
                    }
                } finally {
                    if (process != null) process.destroy();
                    synchronized (LlamaEngineManager.class) {
                        if (Thread.currentThread() == serverThread) {
                            serverThread = null;
                            serverProcess = null;
                            if (process != null || hasError) isRunning = false;
                            roleAdapterReady = false;
                            dialogueAdapterReady = false;
                            forwardAdapterReady = false;
                        }
                    }
                }
            }
        }, "MongLink-Llama");
        serverThread.start();
    }

    public static synchronized void stop() {
        roleAdapterReady = false;
        dialogueAdapterReady = false;
        forwardAdapterReady = false;
        isRunning = false;
        statusMessage = "Đã dừng";
        if (serverThread != null) {
            serverThread.interrupt();
            serverThread = null;
        }
        if (serverProcess != null) {
            try {
                serverProcess.destroy();
                serverProcess = null;
                Log.i(TAG, "[✓] Đã tắt Llama Server process.");
            } catch (Exception e) {
                Log.e(TAG, "Lỗi khi dừng server:", e);
            }
        }
    }

    private static List<String> buildServerCommand(File binary, File modelFile, CpuTopology topo) {
        java.util.ArrayList<String> cmd = new java.util.ArrayList<>();
        cmd.add(binary.getAbsolutePath());
        cmd.add("-m");
        cmd.add(modelFile.getAbsolutePath());
        cmd.add("--host");
        cmd.add("127.0.0.1");
        cmd.add("--port");
        cmd.add(Integer.toString(SERVER_PORT));
        cmd.add("-c");
        cmd.add("512");
        cmd.add("-b");
        cmd.add("256");
        cmd.add("-ub");
        cmd.add("256");
        // Pure ARMv9 Big-Core CPU: pin decode strictly to top 4 big/prime cores (no slow-core barrier drag,
        // leaving mid/little cores free for parallel Piper VITS TTS), use all cores for fast prompt prefill,
        // --poll 80 minimizes futex wake latency across 32 transformer layers on dedicated X-cores,
        // -c 512 keeps 100% of F16 KV cache + scratchpad hot in L3/SLC for max Q5_K_M output tok/s!
        cmd.add("-t");
        cmd.add(Integer.toString(topo.decodeThreads));
        cmd.add("-tb");
        cmd.add(Integer.toString(topo.batchThreads));
        if (topo.decodeMaskHex != null) {
            cmd.add("--cpu-mask");
            cmd.add(topo.decodeMaskHex);
        }
        if (topo.batchMaskHex != null) {
            cmd.add("--cpu-mask-batch");
            cmd.add(topo.batchMaskHex);
        }
        cmd.add("--poll");
        cmd.add("80");
        cmd.add("--flash-attn");
        cmd.add("on");
        cmd.add("--no-warmup");
        cmd.add("--no-webui");
        cmd.add("--parallel");
        cmd.add("1");
        cmd.add("--n-predict");
        cmd.add("256");
        return cmd;
    }

    private static synchronized Process startServerProcess(ProcessBuilder builder) throws IOException {
        if (Thread.currentThread() != serverThread) return null;
        Process process = builder.start();
        serverProcess = process;
        // llama-server writes startup logs before its HTTP worker is available.
        new Thread(() -> {
            try (InputStream input = process.getInputStream()) {
                byte[] buffer = new byte[1024];
                int count;
                while ((count = input.read(buffer)) != -1) {
                    Log.d("LlamaServer", new String(buffer, 0, count, StandardCharsets.UTF_8));
                }
            } catch (IOException ignored) {
                // Stopping the process can close its output pipe.
            }
        }, "MongLink-LlamaLog").start();
        return process;
    }

    static boolean copyAssetRange(FileChannel input, FileChannel output, long offset, long length)
            throws IOException {
        long transferred = 0;
        long totalMb = Math.max(1, length / (1024 * 1024));
        while (transferred < length) {
            long count = input.transferTo(offset + transferred, Math.min(32 * 1024 * 1024, length - transferred), output);
            if (count <= 0) break;
            transferred += count;
            long mb = transferred / (1024 * 1024);
            statusMessage = "Đang giải nén model AI (" + mb + " MB / " + totalMb + " MB)...";
        }
        return transferred == length;
    }

    private static boolean isCompleteModel(File model, long expectedLength) {
        return model.isFile() && model.length() >= MIN_MODEL_SIZE
                && (expectedLength <= 0 || model.length() == expectedLength) && hasGgufHeader(model);
    }

    static boolean hasGgufHeader(File file) {
        try (InputStream input = new FileInputStream(file)) {
            return input.read() == 'G' && input.read() == 'G' && input.read() == 'U' && input.read() == 'F';
        } catch (IOException ignored) {
            return false;
        }
    }

    private static void appendAdapterArguments(List<String> command, File... adapters) {
        StringJoiner argument = new StringJoiner(",");
        for (File adapter : adapters) {
            if (adapter != null) argument.add("adapters/" + adapter.getName() + ":0");
        }
        if (argument.length() != 0) {
            command.add("--lora-scaled");
            command.add(argument.toString());
        }
    }

    private static File stageAdapter(Context context, String kind, String fallback) {
        try {
            String assetName = null;
            String[] bundled = context.getAssets().list("adapters");
            if (bundled != null) {
                String pattern = "hmong-sailor2-" + kind + "-[a-f0-9]{64}\\.gguf";
                for (String candidate : bundled) {
                    if (!candidate.matches(pattern)) continue;
                    if (assetName != null) throw new IOException("Multiple " + kind + " adapters bundled");
                    assetName = candidate;
                }
            }
            if (assetName == null) assetName = fallback;
            return assetName == null ? null : copyRoleAdapter(context, assetName);
        } catch (java.io.FileNotFoundException ignored) {
            // Ordinary APKs have no role adapter.
        } catch (Exception error) {
            Log.w(TAG, "Unable to stage " + kind + " adapter", error);
        }
        return null;
    }

    private static File copyRoleAdapter(Context context, String assetName) throws java.io.IOException {
        try (AssetFileDescriptor descriptor = context.getAssets().openFd("adapters/" + assetName)) {
            long expected = descriptor.getLength();
            File folder = new File(context.getFilesDir(), "adapters");
            if (!folder.isDirectory() && !folder.mkdirs()) return null;
            File target = new File(folder, assetName);
            if (expected > 0 && target.isFile() && target.length() == expected && hasGgufHeader(target)) return target;
            File pending = File.createTempFile("role-adapter-", ".tmp", folder);
            try {
                try (InputStream input = descriptor.createInputStream(); OutputStream output = new FileOutputStream(pending)) {
                    byte[] buffer = new byte[65536];
                    int count;
                    while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
                }
                if (expected > 0 && pending.length() == expected && hasGgufHeader(pending) && pending.renameTo(target)) return target;
                Log.w(TAG, "Unable to install the complete role adapter");
            } finally {
                pending.delete();
            }
        }
        return null;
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
                "hmong-hy-mt3-1.8b-v40_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v39_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v38_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v37_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v34_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v33_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v32_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v31_wise55-imatrix-q5_k_m.gguf",
                "hmong-hy-mt3-1.8b-v23-blackwell-imatrix-q4_k_m.gguf",
                "hmong-hy-mt1.5-1.8b-v22_5-zerop0-imatrix-q4_k_m.gguf",
                "hmong-hy-mt1.5-1.8b-v22-apex-imatrix-q4_k_m.gguf",
                "hmong-hy-mt1.5-1.8b-v21-platinum-imatrix-q4_k_m.gguf",
                "hmong-hy-mt1.5-1.8b-v20-hackathon-master-imatrix-q4_k_m.gguf",
                "hmong-sailor2-1b-v8.1a-soup-q8_0.gguf",
                "hmong-sailor2-1b-v8.1d-soup-q8_0.gguf",
                "hmong-sailor2-1b-v8-q8_0.gguf",
                "hmong-sailor2-1b-v7.1b-soup-q8_0.gguf",
                "hmong-sailor2-1b-v7.1a-soup-q8_0.gguf",
                "hmong-sailor2-1b-v7-q8_0.gguf",
                "hmong-sailor2-1b-v6.1c-soup-q8_0.gguf",
                "hmong-sailor2-1b-v6-q8_0.gguf",
                "hmong-sailor2-1b-v5.3-q8_0.gguf",
                "hmong-sailor2-1b-v5.2-q8_0.gguf",
                "hmong-sailor2-1b-v5.1-q8_0.gguf",
                "hmong-sailor2-1b-v5-q8_0.gguf",
                "hmong-sailor2-1b-v4.1-q8_0.gguf",
                "hmong-sailor2-1b-v4-q8_0.gguf",
                "hmong-sailor2-1b-attention-merge-q8_0.gguf",
                "hmong-sailor2-1b-v3.7-q8_0.gguf",
                "hmong-sailor2-1b-v3.6-q8_0.gguf",
                "hmong-sailor2-1b-v3.5-q8_0.gguf",
                "hmong-sailor2-1b-v3.4-q8_0.gguf",
                "hmong-sailor2-1b-v3.3-q8_0.gguf",
                "hmong-sailor2-1b-v3.2-q8_0.gguf",
                "hmong-sailor2-1b-v3.1-q8_0.gguf",
                "hmong-sailor2-1b-v3-q8_0.gguf",
                "hmong-sailor2-1b-v3-q4_k_m.gguf",
                "hmong-sailor2-1b-v2.1-q4_k_m.gguf",
                "hmong-sailor2-1b-q4_k_m.gguf",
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

    static boolean isServerHealthy(int port) {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) new URL("http://127.0.0.1:" + port + "/health").openConnection();
            connection.setConnectTimeout(350);
            connection.setReadTimeout(350);
            connection.setInstanceFollowRedirects(false);
            return connection.getResponseCode() == HttpURLConnection.HTTP_OK;
        } catch (IOException e) {
            return false;
        } finally {
            if (connection != null) connection.disconnect();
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

    private static void warmUpSystemPrompt(int port) {
        HttpURLConnection conn = null;
        try {
            URL url = new URL("http://127.0.0.1:" + port + "/v1/chat/completions");
            conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("POST");
            conn.setConnectTimeout(3000);
            conn.setReadTimeout(20000);
            conn.setDoOutput(true);
            conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
            String body = "{\"model\":\"local\",\"max_tokens\":1,\"temperature\":0.0,\"cache_prompt\":true,\"messages\":["
                    + "{\"role\":\"system\",\"content\":\"Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.\"},"
                    + "{\"role\":\"user\",\"content\":\"Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\\nXin chào\"}"
                    + "]}";
            try (java.io.OutputStream os = conn.getOutputStream()) {
                os.write(body.getBytes(StandardCharsets.UTF_8));
                os.flush();
            }
            int code = conn.getResponseCode();
            if (code == 200) {
                StringBuilder sb = new StringBuilder();
                try (java.io.BufferedReader br = new java.io.BufferedReader(
                        new java.io.InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) sb.append(line);
                }
                try {
                    org.json.JSONObject json = new org.json.JSONObject(sb.toString());
                    org.json.JSONObject timings = json.optJSONObject("timings");
                    double pps = timings != null ? timings.optDouble("prompt_per_second", 0.0) : 0.0;
                    double dps = timings != null ? timings.optDouble("predicted_per_second", 0.0) : 0.0;
                    Log.i(TAG, String.format(java.util.Locale.US,
                            "[✓] LLM KV-cache warm-up hoàn tất (HTTP 200 | prompt=%.1f t/s | decode=%.1f t/s)", pps, dps));
                } catch (Exception ignored) {
                    Log.i(TAG, "[✓] LLM KV-cache warm-up hoàn tất (HTTP 200)");
                }
            } else {
                Log.w(TAG, "[!] LLM warm-up HTTP " + code);
            }
        } catch (Exception e) {
            Log.w(TAG, "[!] LLM warm-up skipped: " + e.getMessage());
        } finally {
            if (conn != null) conn.disconnect();
        }
    }

    /**
     * Read the exact CPU bitmask permitted by Android's cpuset (/proc/self/status -> Cpus_allowed_list).
     * HyperOS often restricts foreground/normal apps to 4 of 8 cores; exceeding allowedCpus causes
     * ggml barrier spinlock contention (decode collapses from ~21 to 0.3 tok/s!).
     */
    private static long readAllowedCpuMask(int totalCpus) {
        long fullMask = (totalCpus >= 63) ? -1L : ((1L << totalCpus) - 1L);
        try (java.io.BufferedReader br = new java.io.BufferedReader(new java.io.FileReader("/proc/self/status"))) {
            String line;
            while ((line = br.readLine()) != null) {
                if (!line.startsWith("Cpus_allowed_list:")) continue;
                long mask = 0L;
                for (String part : line.substring(line.indexOf(':') + 1).trim().split(",")) {
                    String s = part.trim();
                    if (s.isEmpty()) continue;
                    String[] range = s.split("-");
                    int lo = Integer.parseInt(range[0].trim());
                    int hi = range.length > 1 ? Integer.parseInt(range[1].trim()) : lo;
                    for (int c = Math.max(0, lo); c <= Math.min(totalCpus - 1, hi); c++) {
                        mask |= (1L << c);
                    }
                }
                if (mask != 0L) return mask;
            }
        } catch (Exception ignored) {
        }
        return fullMask;
    }

    /**
     * Dynamically detect top big/prime core cluster INSIDE the app's allowed cpuset:
     * - Full 8-core cpuset (e.g. Game Turbo / Performance): top 4 big/prime cores for decode, up to 6 for batch;
     *   leaves 2-4 cores 100% free for Piper VITS TTS + Zipformer ASR + WebView.
     * - Restricted 4-core cpuset (e.g. HyperOS default): uses -t 3 -tb 3 strictly inside Cpus_allowed_list,
     *   leaving 1 full core uncontended for Live ASR, Piper TTS & UI (prevents 21 -> 0.3 tok/s collapse!).
     */
    private static CpuTopology detectCpuTopology(int totalCpus) {
        int n = Math.max(1, Math.min(totalCpus, 32));
        long allowedMask = readAllowedCpuMask(n);
        long[] freqs = new long[n];
        long maxFreq = 0L;
        for (int i = 0; i < n; i++) {
            File f = new File("/sys/devices/system/cpu/cpu" + i + "/cpufreq/cpuinfo_max_freq");
            if (!f.exists()) continue;
            try (java.io.BufferedReader br = new java.io.BufferedReader(new java.io.FileReader(f))) {
                String line = br.readLine();
                if (line != null) {
                    long khz = Long.parseLong(line.trim());
                    freqs[i] = khz;
                    if (((allowedMask & (1L << i)) != 0L) && khz > maxFreq) maxFreq = khz;
                }
            } catch (Exception ignored) {}
        }
        java.util.List<Integer> allowedCores = new java.util.ArrayList<>();
        for (int i = 0; i < n; i++) {
            if ((allowedMask & (1L << i)) != 0L) allowedCores.add(i);
        }
        if (allowedCores.isEmpty()) {
            for (int i = 0; i < n; i++) allowedCores.add(i);
        }
        int allowedCount = allowedCores.size();
        if (maxFreq <= 0L) {
            int dt = Math.max(2, Math.min(4, allowedCount - 1));
            int bt = (allowedCount <= 5) ? dt : Math.min(6, allowedCount - 1);
            return new CpuTopology(n, dt, bt, null, null);
        }
        allowedCores.sort((a, b) -> Long.compare(freqs[b], freqs[a]));

        long bigThreshold = (long) (maxFreq * 0.78);
        int bigAllowed = 0;
        for (int c : allowedCores) {
            if (freqs[c] >= bigThreshold) bigAllowed++;
        }
        int maxSafeThreads = Math.max(1, allowedCount - 1);
        int decodeThreads;
        int batchThreads;
        if (allowedCount <= 5) {
            // Restricted cpuset (e.g. HyperOS 4 cores): fit strictly inside cpuset with 1 core free for ASR/TTS/UI
            decodeThreads = Math.max(2, Math.min(4, maxSafeThreads));
            batchThreads = decodeThreads;
        } else {
            // Full 6-8 core cpuset: top 4 big/prime cores for decode, up to 6 for batch (never exceeds allowed-1)
            decodeThreads = Math.max(2, Math.min(4, Math.min(Math.max(4, bigAllowed), maxSafeThreads)));
            batchThreads = Math.max(decodeThreads, Math.min(6, maxSafeThreads));
        }
        long decodeMask = 0L;
        for (int i = 0; i < Math.min(decodeThreads, allowedCount); i++) {
            decodeMask |= (1L << allowedCores.get(i));
        }
        long batchMask = 0L;
        for (int i = 0; i < Math.min(batchThreads, allowedCount); i++) {
            batchMask |= (1L << allowedCores.get(i));
        }
        Log.i(TAG, "[*] Cpuset-aware topology: total=" + n + ", allowed=" + allowedCount
                + " (0x" + Long.toHexString(allowedMask) + "), bigAllowed=" + bigAllowed);
        return new CpuTopology(
                n,
                decodeThreads,
                batchThreads,
                "0x" + Long.toHexString(decodeMask),
                "0x" + Long.toHexString(batchMask)
        );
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
