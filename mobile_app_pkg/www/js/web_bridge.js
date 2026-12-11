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
  // Poll fast until the engines are up (an on-device server is ready in a few seconds),
  // then every 15 s; otherwise the first sentence waits up to 15 s for a stale "not ready".
  (async function pollHealth() {
    await refreshHealth();
    setTimeout(pollHealth, health.ready ? 15000 : 500);
  })();
  window.addEventListener('online', refreshHealth);
  window.addEventListener('offline', refreshHealth);

  let currentAudio = null;
  const ttsUrl = (text, lang, rate) => api("/api/tts_stream?") + "text=" + encodeURIComponent(text) +
    "&lang=" + encodeURIComponent(lang || "vi") + "&rate=" + encodeURIComponent(rate || 1);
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

  // Live recognition while the user speaks, on the iOS app's own server: the clip is decoded as it
  // arrives, so only its last fraction of a second is left when recording stops. Same calls as the
  // Android bridge (begin / feed 16 kHz Int16 PCM as base64 / finish / cancel); finish returns a Promise.
  const live = { id: null, chain: null, partial: "" };
  const liveAsr = !window.LOIBAN_IOS_APP ? {} : {
    beginLiveAsr: function (direction) {
      const id = Math.random().toString(36).slice(2);
      const lang = direction === "hmong_to_vi" ? "hmong" : "vi";
      Object.assign(live, { id, partial: "" });
      live.chain = fetch(api("/api/asr_stream?op=start&id=" + id + "&lang=" + lang), { method: "POST" })
        .then((r) => { if (!r.ok) throw new Error("asr_stream start " + r.status); });
      live.chain.catch(() => {});
      return true;
    },
    feedLiveAsrPcm: function (b64) {
      const id = live.id;
      if (!id) return "";
      const bin = atob(b64);
      const pcm = new Float32Array(bin.length >> 1);
      for (let i = 0; i < pcm.length; i++) {
        const v = bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8);
        pcm[i] = (v > 32767 ? v - 65536 : v) / 32768;
      }
      live.chain = live.chain.then(() => fetch(api("/api/asr_stream?op=feed&id=" + id + "&sr=16000"), {
        method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: pcm.buffer,
      })).then(async (r) => {
        if (!r.ok) throw new Error("asr_stream feed " + r.status);
        const text = (await r.json()).text || "";
        if (live.id === id) live.partial = text;
      });
      live.chain.catch(() => {});
      return live.partial;
    },
    finishLiveAsr: async function () {
      const id = live.id;
      live.id = null;
      if (!id) return "";
      try {
        await live.chain;
        const r = await fetch(api("/api/asr_stream?op=finish&id=" + id), { method: "POST" });
        return r.ok ? (await r.json()).text || "" : "";
      } catch (e) {
        return "";  // the caller falls back to recognising the whole clip
      }
    },
    cancelLiveAsr: function () {
      const id = live.id;
      live.id = null;
      if (id) fetch(api("/api/asr_stream?op=cancel&id=" + id), { method: "POST" }).catch(() => {});
    },
  };

  window.AndroidLlama = {
    ...liveAsr,
    _isWebMock: true,
    apiUrl: api,
    // Return Promises; translatorService awaits them.
    transcribeHmongWav: (b64) => transcribe(b64, "hmong"),
    transcribeViWav: (b64) => transcribe(b64, "vi"),

    isAiReady: () => health.ready,
    getAiOverallStatus: () => health.status,
    rescan: refreshHealth,

    // Asks the server to synthesize (and cache) the clause that plays next, while this one plays.
    preSynthesizeNative: function (text, lang, rate) {
      if (!health.ttsReady || !text || !text.trim()) return;
      fetch(ttsUrl(text, lang, rate), { cache: "no-store" }).then((r) => r.arrayBuffer()).catch(() => {});
    },

    speakNative: function (text, lang, rate, pitch, id) {
      if (!health.ttsReady) return false; // let caller fall back to speechSynthesis
      return playUrl(ttsUrl(text, lang, rate), id || "monglink-speech");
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
