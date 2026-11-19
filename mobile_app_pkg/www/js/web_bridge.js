// Web Bridge for running Lời Bản in Browser
console.log(">>> Lời Bản Web Bridge Initializing...");

const isNativeAndroid = typeof window.AndroidLlama !== 'undefined' &&
  typeof window.AndroidLlama.setKeepScreenOn === 'function' &&
  !window.AndroidLlama._isWebMock;

if (!isNativeAndroid) {
  window.AndroidLlama = {
    _isWebMock: true,
    transcribeHmongWav: function (b64) {
      try {
        const xhr = new XMLHttpRequest();
        xhr.open("POST", "/api/transcribe_b64", false);
        xhr.setRequestHeader("Content-Type", "application/json");
        xhr.send(JSON.stringify({ base64: b64, lang: "hmong" }));
        if (xhr.status === 200) {
          const res = JSON.parse(xhr.responseText);
          return res.text || "";
        }
      } catch (e) {
        // silent fail on web mock
      }
      return "";
    },

    transcribeViWav: function (b64) {
      try {
        const xhr = new XMLHttpRequest();
        xhr.open("POST", "/api/transcribe_b64", false);
        xhr.setRequestHeader("Content-Type", "application/json");
        xhr.send(JSON.stringify({ base64: b64, lang: "vi" }));
        if (xhr.status === 200) {
          const res = JSON.parse(xhr.responseText);
          return res.text || "";
        }
      } catch (e) {
        // silent fail on web mock
      }
      return "";
    },

    speakNative: function (text, lang) {
      try {
        const audio = new Audio("/api/tts_stream?text=" + encodeURIComponent(text) + "&lang=" + encodeURIComponent(lang || "vi"));
        audio.play().catch(err => console.warn("[WebBridge] Audio play failed:", err));
        window.dispatchEvent(new CustomEvent("nativeSpeechFinished", { detail: { id: "monglink-speech" } }));
      } catch (e) {
        console.error("[WebBridge] TTS error:", e);
      }
    },

    playNativeAudioFile: function (filePath, id) {
      const audio = new Audio("./" + filePath);
      audio.onended = () => {
        window.dispatchEvent(new CustomEvent("nativeSpeechFinished", { detail: { id: id } }));
      };
      audio.play().catch(e => {
        window.dispatchEvent(new CustomEvent("nativeSpeechFinished", { detail: { id: id } }));
      });
      return true;
    },

    stopSpeaking: function () {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    }
  };
  console.log(">>> Lời Bản Web Bridge Mock registered (Browser mode)");
} else {
  console.log(">>> Lời Bản Native Android Bridge Detected! Preserving native interface.");
}
