import { createHash, randomBytes } from 'node:crypto';
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { setTimeout } from 'node:timers/promises';

const [origin, option] = process.argv.slice(2);
const base = new URL(origin);
if (base.protocol !== 'https:' || base.username || base.password) throw Error('Use the HTTPS Netlify project URL.');
const state = process.env.MONG_RECORDER_STATE || join(process.env.LOCALAPPDATA || homedir(), 'MongLinkRecorder');
const adminKey = (await readFile(join(state, 'admin-key.txt'), 'utf8')).trim();
const localRoot = resolve(state, 'data');
const etags = new Map();

async function atomic(path, content) {
  await mkdir(dirname(path), { recursive: true });
  const pending = path + '.' + randomBytes(5).toString('hex') + '.pending';
  await writeFile(pending, content, { mode: 0o600 });
  await rename(pending, path);
}

async function sync() {
  const route = new URL('/api/admin/backup', base);
  const headers = { Authorization: 'Bearer ' + adminKey };
  const listing = await fetch(route, { headers, signal: AbortSignal.timeout(30000), redirect: 'error' });
  if (!listing.ok) throw Error('Netlify inventory returned ' + listing.status);
  let copied = 0;
  for (const { key } of await listing.json()) {
    if (typeof key !== 'string' || !key.split('/').every(part => /^[A-Za-z0-9-][A-Za-z0-9_.-]*$/u.test(part))) {
      throw Error('Unexpected backup path.');
    }
    route.searchParams.set('file', key);
    const previous = etags.get(key);
    const resp = await fetch(route, { headers: { ...headers, ...(previous ? { 'If-None-Match': previous } : {}) },
      signal: AbortSignal.timeout(30000), redirect: 'error' });
    if (resp.status === 304) continue;
    if (!resp.ok) throw Error('Netlify download returned ' + resp.status);
    const bytes = Buffer.from(await resp.arrayBuffer());
    const dest = join(localRoot, ...key.split('/'));
    if (key.startsWith('ban-thu/')) {
      const metadata = JSON.parse(decodeURIComponent(resp.headers.get('x-mong-backup-metadata') || ''));
      if (createHash('sha256').update(bytes).digest('hex') !== metadata.wavSha256 ||
          key.split('/').at(-1) !== metadata.promptId + '.wav') throw Error('Recording checksum mismatch.');
      const original = await readFile(dest).catch(error => {
        if (error.code !== 'ENOENT') throw error;
      });
      if (original && !original.equals(bytes)) {
        console.error('A local recording differs for', key);
        continue;
      }
      await atomic(dest.replace(/\.wav$/u, '.json'), JSON.stringify({ promptId: metadata.promptId,
        text: metadata.text, wavSha256: metadata.wavSha256,
        ...(metadata.speechMode === 'free' && { speechMode: 'free' }) }));
    }
    await atomic(dest, bytes);
    etags.set(key, resp.headers.get('etag'));
    copied++;
  }
  if (copied) console.log('Copied', copied, 'Netlify records for Drive backup.');
}

do {
  try { await sync(); }
  catch (error) {
    if (option !== '--watch') throw error;
    console.error(error.message);
  }
  if (option === '--watch') await setTimeout(60000);
} while (option === '--watch');
