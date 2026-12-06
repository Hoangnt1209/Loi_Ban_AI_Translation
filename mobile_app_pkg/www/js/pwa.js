/**
 * js/pwa.js — Progressive Web App layer (plain script, no build step).
 *
 * - Registers the service worker only when supported (feature detection).
 * - iOS has no install API, so on iPhone/iPad Safari we show a step-by-step
 *   "Add to Home Screen" guide; inside Zalo/Facebook/Chrome on iOS we ask the
 *   user to open the link in Safari first.
 * - Android: points to the APK (AI runs on the phone, no signal needed) instead of
 *   installing the web version. Desktop Chrome: native beforeinstallprompt.
 * - Notifications fall back to in-app toasts (no push dependency).
 * - Everything is skipped inside the native Android APK.
 */
(function () {
  'use strict';

  var bridge = window.AndroidLlama;
  var isNativeApp = !!(bridge && !bridge._isWebMock);
  var DISMISS_KEY = 'loiban.installGuide.dismissedAt';
  var DISMISS_DAYS = 7;
  var APK_URL = window.LOIBAN_APK_URL ||
    'https://drive.google.com/file/d/1xTL5x8gZM9RzECCfI_5npfaf4Us_ZH6Y/view';

  // ---------- storage (may throw in private mode) ----------
  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) {}
    return null;
  }

  // ---------- environment detection ----------
  var ua = navigator.userAgent || '';
  var isIOS = /iPad|iPhone|iPod/.test(ua) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1 && !/Android/i.test(ua)); // iPadOS 13+
  var isAndroid = /Android/i.test(ua);
  var iosMatch = ua.match(/OS (\d+)[_.](\d+)/);
  var iosVersion = isIOS && iosMatch ? parseFloat(iosMatch[1] + '.' + iosMatch[2]) : null;
  // Safari 26 (iOS 26) freezes the OS number in the UA at 18.x, so read Safari's own
  // version: from 26 the Share button moved from the toolbar into the page menu.
  var safariMajor = parseInt((ua.match(/Version\/(\d+)/) || [])[1] || '0', 10);
  var newSafariUI = isIOS && safariMajor >= 26;
  var inAppBrowser = /FBAN|FBAV|FB_IAB|Instagram|Zalo|Line\/|Messenger|TikTok/i.test(ua);
  var iosOtherBrowser = isIOS && /CriOS|FxiOS|EdgiOS|OPiOS|GSA\//.test(ua);
  var isStandalone = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
    navigator.standalone === true;
  // CSS hook for the home-screen app (see "Installed app" in responsive.css)
  if (isStandalone) document.documentElement.classList.add('is-standalone');

  var env = {
    isIOS: isIOS,
    isAndroid: isAndroid,
    iosVersion: iosVersion,
    iosSupported: iosVersion === null || iosVersion >= 16,
    isIOSSafari: isIOS && !inAppBrowser && !iosOtherBrowser,
    safariMajor: safariMajor,
    inAppBrowser: inAppBrowser,
    isStandalone: isStandalone,
    isNativeApp: isNativeApp,
    supports: {
      serviceWorker: 'serviceWorker' in navigator && window.isSecureContext !== false,
      microphone: !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia),
      wakeLock: 'wakeLock' in navigator,
      clipboard: !!(navigator.clipboard && navigator.clipboard.writeText),
      notifications: 'Notification' in window && 'PushManager' in window,
    },
  };

  // ---------- in-app toast (notification fallback) ----------
  var toastTimer = null;
  function toast(message, actionLabel, onAction, ms) {
    var el = document.getElementById('pwa-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'pwa-toast';
      el.className = 'pwa-toast';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      document.body.appendChild(el);
    }
    el.innerHTML = '';
    var text = document.createElement('span');
    text.textContent = message;
    el.appendChild(text);
    if (actionLabel) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = actionLabel;
      btn.onclick = function () { el.classList.remove('show'); onAction && onAction(); };
      el.appendChild(btn);
    }
    requestAnimationFrame(function () { el.classList.add('show'); });
    clearTimeout(toastTimer);
    if (ms !== 0) toastTimer = setTimeout(function () { el.classList.remove('show'); }, ms || 4500);
  }

  // ---------- bottom sheet ----------
  var SHARE_ICON = '<svg class="pwa-icon-inline" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="M8 7l4-4 4 4"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';
  var MENU_ICON = '<svg class="pwa-icon-inline" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg>';
  var ADD_ICON = '<svg class="pwa-icon-inline" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4"/><path d="M12 8v8M8 12h8"/></svg>';

  function openSheet(html, onClose) {
    closeSheet();
    var overlay = document.createElement('div');
    overlay.className = 'pwa-sheet-overlay';
    overlay.id = 'pwa-sheet-overlay';
    overlay.innerHTML = '<div class="pwa-sheet" role="dialog" aria-modal="true" aria-labelledby="pwa-sheet-title">' + html + '</div>';
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay || (e.target.closest && e.target.closest('[data-pwa-close]'))) {
        closeSheet();
        onClose && onClose();
      }
    });
    document.body.appendChild(overlay);
    requestAnimationFrame(function () { overlay.classList.add('open'); });
    return overlay;
  }
  function closeSheet() {
    var old = document.getElementById('pwa-sheet-overlay');
    if (old) old.remove();
  }

  function copyLink(btn) {
    var url = location.origin + location.pathname;
    function done() { btn.textContent = 'Đã chép liên kết ✓'; }
    if (env.supports.clipboard) {
      navigator.clipboard.writeText(url).then(done, function () { window.prompt('Chép liên kết này:', url); });
    } else {
      window.prompt('Chép liên kết này:', url);
    }
  }

  function showIOSGuide() {
    var html;
    if (env.isIOS && !env.isIOSSafari) {
      html =
        '<h2 id="pwa-sheet-title">Mở bằng Safari để cài</h2>' +
        '<p class="pwa-lead">Trên iPhone, chỉ trình duyệt <b>Safari</b> mới cài được Lời Bản ra màn hình chính.</p>' +
        '<ol class="pwa-steps">' +
        '<li><span>Bấm nút <b>Chép liên kết</b> bên dưới.</span></li>' +
        '<li><span>Mở ứng dụng <b>Safari</b> (biểu tượng la bàn xanh).</span></li>' +
        '<li><span>Dán liên kết vào ô địa chỉ rồi bấm <b>Đi</b>.</span></li>' +
        '</ol>' +
        (env.inAppBrowser ? '<p class="pwa-note">Đang mở trong Zalo/Facebook? Bấm dấu <b>⋯</b> góc trên rồi chọn <b>Mở bằng Safari</b>.</p>' : '') +
        '<div class="pwa-actions"><button type="button" class="pwa-btn" id="pwa-copy">Chép liên kết</button>' +
        '<button type="button" class="pwa-btn secondary" data-pwa-close>Để sau</button></div>';
    } else {
      html =
        '<h2 id="pwa-sheet-title">Cài Lời Bản lên iPhone</h2>' +
        '<p class="pwa-lead">Chỉ 3 bước, không cần App Store. Sau khi cài, mở Lời Bản từ màn hình chính như ứng dụng thường.</p>' +
        '<ol class="pwa-steps">' +
        (newSafariUI
          ? '<li><span>Bấm nút menu ' + MENU_ICON + ' ở đầu ô địa chỉ, rồi chọn <b>Chia sẻ</b> ' + SHARE_ICON + '. (Nếu thanh dưới có sẵn nút Chia sẻ thì bấm luôn.)</span></li>' +
            '<li><span>Bấm <b>Xem thêm</b>, rồi chọn <b>Thêm vào MH chính</b> ' + ADD_ICON + '.</span></li>'
          : '<li><span>Bấm nút <b>Chia sẻ</b> ' + SHARE_ICON + ' ở thanh dưới cùng của Safari (iPad: góc trên bên phải).</span></li>' +
            '<li><span>Kéo xuống, chọn <b>Thêm vào MH chính</b> ' + ADD_ICON + '.</span></li>') +
        '<li><span>Bấm <b>Thêm</b> ở góc trên bên phải. Biểu tượng Lời Bản sẽ xuất hiện trên màn hình chính.</span></li>' +
        '</ol>' +
        (!env.iosSupported ? '<p class="pwa-note">Máy đang chạy iOS ' + env.iosVersion + '. Lời Bản cần <b>iOS 16 trở lên</b>; bạn vẫn có thể dùng trực tiếp trên Safari.</p>' : '') +
        '<p class="pwa-note">Lần đầu nói vào micro, iPhone sẽ hỏi quyền — chọn <b>Cho phép</b>. Dịch giọng nói cần có mạng; Từ điển và Phát loa dùng được cả khi mất sóng.</p>' +
        '<div class="pwa-actions"><button type="button" class="pwa-btn" data-pwa-close>Để sau, dùng bản web</button></div>';
    }
    var sheet = openSheet(html, function () { store(DISMISS_KEY, String(Date.now())); });
    var copyBtn = sheet.querySelector('#pwa-copy');
    if (copyBtn) copyBtn.addEventListener('click', function () { copyLink(copyBtn); });
  }

  function recentlyDismissed() {
    var t = parseInt(store(DISMISS_KEY) || '0', 10);
    return t && Date.now() - t < DISMISS_DAYS * 864e5;
  }

  // ---------- install banners: APK on Android, web install on desktop ----------
  var deferredPrompt = null;
  function showBanner(html, actionHtml, onAction) {
    if (document.getElementById('pwa-banner') || recentlyDismissed()) return;
    var b = document.createElement('div');
    b.id = 'pwa-banner';
    b.className = 'pwa-banner';
    b.innerHTML = '<span>' + html + '</span>' + actionHtml +
      '<button type="button" class="pwa-close" aria-label="Đóng">×</button>';
    b.querySelector('.pwa-btn').addEventListener('click', function () {
      b.remove();
      onAction && onAction();
    });
    b.querySelector('.pwa-close').onclick = function () {
      b.remove();
      store(DISMISS_KEY, String(Date.now()));
    };
    document.body.appendChild(b);
  }
  function showInstallBanner() {
    showBanner('Cài Lời Bản ra màn hình chính để mở nhanh hơn.',
      '<button type="button" class="pwa-btn">Cài đặt</button>',
      function () {
        if (!deferredPrompt) return;
        deferredPrompt.prompt();
        deferredPrompt = null;
      });
  }
  function showApkBanner() {
    // The APK runs all three AI models on the phone, so it works without signal.
    showBanner('Có bản Android chạy AI <b>không cần mạng</b>. File ~1,5 GB, nên tải bằng Wi\u2011Fi.',
      '<a class="pwa-btn" href="' + APK_URL + '" target="_blank" rel="noopener">Tải APK</a>');
  }

  // ---------- service worker ----------
  function registerServiceWorker() {
    if (!env.supports.serviceWorker) return;
    var reloading = false;
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      if (reloading) return;
      reloading = true;
      location.reload();
    });
    navigator.serviceWorker.register('./sw.js').then(function (reg) {
      reg.addEventListener('updatefound', function () {
        var worker = reg.installing;
        if (!worker) return;
        worker.addEventListener('statechange', function () {
          if (worker.state === 'installed' && navigator.serviceWorker.controller) {
            // "Tải lại" activates the waiting version; the page reloads once it has taken over.
            toast('Đã có phiên bản Lời Bản mới.', 'Tải lại', function () { worker.postMessage('skipWaiting'); }, 0);
          }
        });
      });
    }).catch(function (e) { console.warn('[PWA] Service worker không đăng ký được:', e); });
  }

  // ---------- network status ----------
  function watchNetwork() {
    window.addEventListener('offline', function () {
      toast('Mất kết nối mạng. Dịch giọng nói tạm ngưng — Từ điển và Phát loa vẫn dùng được.', null, null, 6000);
    });
    window.addEventListener('online', function () {
      toast('Đã có mạng trở lại.');
    });
  }

  window.LoiBanPWA = { env: env, toast: toast, showIOSGuide: showIOSGuide, closeSheet: closeSheet };

  if (isNativeApp) return;

  registerServiceWorker();
  watchNetwork();

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferredPrompt = e;
    // On Android we recommend the APK instead of installing the web version.
    if (!isAndroid && document.body.dataset.pwaAuto !== 'off') showInstallBanner();
  });

  function autoGuide() {
    if (document.body.dataset.pwaAuto === 'off') return;
    var fromQR = /[?&]install=/.test(location.search);
    if (env.isIOS && !env.isStandalone && (fromQR || !recentlyDismissed())) {
      showIOSGuide(); // first thing the visitor sees; the sheet sits above the splash screen
    } else if (isAndroid && !env.isStandalone) {
      showApkBanner();
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', autoGuide);
  else autoGuide();
})();
