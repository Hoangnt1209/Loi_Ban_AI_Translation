// Generates the iOS launch images (apple-touch-startup-image) for the home-screen app.
// iOS shows them while the page loads, instead of a blank white screen.
// They are screenshots of the app's own splash (#app-bootstrap-screen), so the hand-over
// from the iOS image to the real splash is seamless.
//
//   node scripts/make-ios-splash.cjs <dir containing node_modules/playwright>
//
// Writes www/splash/*.png and prints the <link> tags to paste into www/index.html.
const path = require('path'), fs = require('fs');
const { webkit } = require(path.join(process.argv[2] || '.', 'node_modules', 'playwright'));
const WWW = path.join(__dirname, '..', 'www');
const OUT = path.join(WWW, 'splash');

// Portrait CSS size and pixel ratio of current iPhones and iPads.
const DEVICES = [
  [440, 956, 3], [430, 932, 3], [420, 912, 3], [402, 874, 3], [393, 852, 3], [390, 844, 3],
  [428, 926, 3], [414, 896, 3], [414, 896, 2], [375, 812, 3], [414, 736, 3], [375, 667, 2], [320, 568, 2],
  [1032, 1376, 2], [1024, 1366, 2], [834, 1210, 2], [834, 1194, 2], [820, 1180, 2], [834, 1112, 2],
  [810, 1080, 2], [768, 1024, 2], [744, 1133, 2],
];

const HTML = `<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="css/tokens.css"><link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/components.css"><link rel="stylesheet" href="css/government-theme.css">
<style>*{animation:none!important;transition:none!important}</style></head><body>
<div class="app-bootstrap-screen">
  <div class="bootstrap-brand-lockup"><img class="bootstrap-brand-logo" src="logo_loi_ban.png" alt=""></div>
  <div class="bootstrap-subtitle">TRỢ LÝ PHIÊN DỊCH TIẾNG MÔNG</div>
  <div class="bootstrap-drum-wrapper"><img class="bootstrap-spinning-drum" src="trong_dong.svg" alt=""></div>
  <div class="bootstrap-divider"></div>
  <div class="bootstrap-status">Đang mở ứng dụng...</div>
  <div class="bootstrap-footer">ĐỒNG HÀNH DATA FOR LIFE</div>
</div></body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = path.join(WWW, '__splash.html');
  fs.writeFileSync(tmp, HTML);
  const b = await webkit.launch();
  const links = [];
  try {
    for (const [w, h, d] of DEVICES) {
      const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: d });
      await p.goto('file://' + tmp); await p.waitForTimeout(300);
      const name = `splash-${w * d}x${h * d}.png`;
      await p.screenshot({ path: path.join(OUT, name) });
      await p.close();
      links.push(`  <link rel="apple-touch-startup-image" href="splash/${name}?v=2" media="(device-width: ${w}px) and (device-height: ${h}px) and (-webkit-device-pixel-ratio: ${d}) and (orientation: portrait)">`);
    }
  } finally { fs.unlinkSync(tmp); await b.close(); }
  console.log(links.join('\n'));
})().catch((e) => { console.error(e); process.exit(1); });
