import { copyFile, mkdir, writeFile } from 'node:fs/promises';

const publish = new URL('./netlify-public/', import.meta.url);
await mkdir(publish, { recursive: true });
for (const file of ['index.html', 'admin.html', 'auditor.html', 'app.js', 'admin.js', 'auditor.js',
  'recording-audio.js', 'style.css', 'logo_loi_ban.png']) {
  await copyFile(new URL('./remote/' + file, import.meta.url), new URL(file, publish));
}
await writeFile(new URL('_redirects', publish),
  '/admin /admin.html 200\n/quan-ly /admin 301\n/auditor /auditor.html 200\n/api/* /.netlify/functions/recorder/:splat 200\n');
await writeFile(new URL('_headers', publish), [
  '/*', '  X-Content-Type-Options: nosniff', '  Referrer-Policy: no-referrer',
  '  Permissions-Policy: microphone=(self), camera=(), geolocation=()',
  "  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; media-src 'self' blob:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
  '',
].join('\n'));
