// Web Bridge for running Lời Bản in a browser / iOS PWA.
// On Android the native bridge (window.AndroidLlama) runs the models on-device.
// In a browser the same interface is emulated by calling the hosted AI backend
// (Modal) on the same origin, or on window.LOIBAN_API_BASE if set.
console.log(">>> Lời Bản Web Bridge Initializing...");

const isNativeAndroid = typeof window.AndroidLlama !== 'undefined' &&
  typeof window.AndroidLlama.setKeepScreenOn === 'function' &&
  !window.AndroidLlama._isWebMock;

if (!isNativeAndroid) {
  const API_BASE = (window.LOIBAN_API_BASE || '').replace(/\/$/, '');
  const api = (path) => API_BASE + path;

  // Cached backend health, refreshed in the background so the synchronous
  // status getters used by SettingsTab never block.
  const health = { ready: false, ttsReady: false, status: 'Đang kết nối máy chủ AI...' };
  async function refreshHealth() {
    if (!navigator.onLine) {
      health.ready = health.ttsReady = false;
      health.status = 'Không có mạng — chỉ dùng được Từ điển và Phát loa có sẵn.';
      return;
    }
    try {
      const res = await fetch(api('/api/health'), { cache: 'no-store' });
      const data = res.ok ? await res.json() : null;
      health.ready = !!(data && data.ok);
      health.ttsReady = !!(data && data.engines && data.engines.tts === 'ready');
      health.status = health.ready
        ? 'Máy chủ AI trực tuyến đã sẵn sàng'
        : (!data || data.loading)
          ? 'Máy chủ AI đang khởi động, vui lòng chờ...'
          : 'Máy chủ AI chưa nạp đủ mô hình. Báo quản trị viên kiểm tra.';
    } catch (e) {
      health.ready = health.ttsReady = false;
      health.status = 'Chưa kết nối được máy chủ AI. Kiểm tra mạng.';
    }
  }
  refreshHealth();
  setInterval(refreshHealth, 15000);
  window.addEventListener('online', refreshHealth);
  window.addEventListener('offline', refreshHealth);

  let currentAudio = null;
  const finished = (id) =>
    window.dispatchEvent(new CustomEvent("nativeSpeechFinished", { detail: { id } }));

  function playUrl(url, id) {
    if (currentAudio) { try { currentAudio.pause(); } catch (e) {} }
    const audio = new Audio(url);
    currentAudio = audio;
    audio.onended = () => finished(id);
    audio.onerror = () => finished(id);
    audio.play().catch(() => finished(id));
    return true;
  }

  async function transcribe(b64, lang) {
    try {
      const res = await fetch(api("/api/transcribe_b64"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ base64: b64, lang }),
      });
      if (res.ok) return (await res.json()).text || "";
    } catch (e) {
      // network error: caller shows the in-app "not recognised" message
    }
    return "";
  }

  window.AndroidLlama = {
    _isWebMock: true,
    apiUrl: api,
    // Return Promises; translatorService awaits them.
    transcribeHmongWav: (b64) => transcribe(b64, "hmong"),
    transcribeViWav: (b64) => transcribe(b64, "vi"),

    isAiReady: () => health.ready,
    getAiOverallStatus: () => health.status,
    rescan: refreshHealth,

    preSynthesizeNative: function (text, lang, rate) {
      if (!health.ttsReady || !text || !text.trim()) return;
      const q = "text=" + encodeURIComponent(text) + "&lang=" + encodeURIComponent(lang || "vi") +
        "&rate=" + encodeURIComponent(rate || 1);
      // Warm HTTP cache in background while previous clause plays (server sets Cache-Control: max-age=86400)
      fetch(api("/api/tts_stream?") + q).catch(() => {});
    },

    speakNative: function (text, lang, rate, pitch, id) {
      if (!health.ttsReady) return false; // let caller fall back to speechSynthesis
      const q = "text=" + encodeURIComponent(text) + "&lang=" + encodeURIComponent(lang || "vi") +
        "&rate=" + encodeURIComponent(rate || 1);
      return playUrl(api("/api/tts_stream?") + q, id || "monglink-speech");
    },

    speakNativeStreaming: function (text, lang, rate, pitch, id) {
      return this.speakNative(text, lang, rate, pitch, id);
    },

    playNativeAudioFile: (filePath, id) => playUrl("./" + filePath, id),

    stopSpeaking: function () {
      if (currentAudio) { try { currentAudio.pause(); } catch (e) {} currentAudio = null; }
      if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    }
  };
  console.log(">>> Lời Bản Web Bridge Mock registered (Browser mode)");
} else {
  console.log(">>> Lời Bản Native Android Bridge Detected! Preserving native interface.");
}
