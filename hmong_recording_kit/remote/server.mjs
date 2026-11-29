import { createServer } from 'node:http';
import { createHash, createHmac, randomBytes, timingSafeEqual } from 'node:crypto';
import { mkdir, readFile, writeFile, rename, readdir, stat } from 'node:fs/promises';
import { homedir } from 'node:os';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';

const here = dirname(fileURLToPath(import.meta.url));
const state = process.env.MONG_RECORDER_STATE || join(process.env.LOCALAPPDATA || homedir(), 'MongLinkRecorder');
const port = Number(process.env.MONG_RECORDER_PORT || 8733);
const speakers = ['CB01', 'CB02', 'CB03'];
const hosted = process.env.MONG_RECORDER_MODE === 'netlify';
const outreachMaxBytes = (hosted ? 4 : 12) * 1024 * 1024;
let cloudData;
export function configureCloud(data) { cloudData = data; }
const publicFiles = {
  '/': ['index.html', 'text/html; charset=utf-8'],
  '/app.js': ['app.js', 'text/javascript; charset=utf-8'],
  '/style.css': ['style.css', 'text/css; charset=utf-8'],
  '/logo_loi_ban.png': ['logo_loi_ban.png', 'image/png'],
  '/admin': ['admin.html', 'text/html; charset=utf-8'],
  '/admin.js': ['admin.js', 'text/javascript; charset=utf-8'],
  '/auditor': ['auditor.html', 'text/html; charset=utf-8'],
  '/auditor/': ['auditor.html', 'text/html; charset=utf-8'],
  '/auditor.js': ['auditor.js', 'text/javascript; charset=utf-8'],
  '/recording-audio.js': ['recording-audio.js', 'text/javascript; charset=utf-8'],
};
const voiceRoot = join(state, 'data', 'ban-thu');
const profileRoot = join(state, 'data', 'nguoi-thu');
const recoveryRoot = join(state, 'data', 'hoi-phuc');
const outreachRoot = join(state, 'data', 'tuyen-truyen');
const auditRoot = join(state, 'data', 'duyet-ban-thu');
const batchFile = join(state, 'data', 'kich-ban-bo-sung.json');
const drafts = hosted ? null : JSON.parse(await readFile(join(here, 'outreach.json'), 'utf8'));
const outreachDrafts = () => hosted ? cloudData.outreach : drafts;
const hasDraft = id => outreachDrafts().some(row => row.id === id);
if (!hosted) {
  await mkdir(profileRoot, { recursive: true });
  await mkdir(recoveryRoot, { recursive: true });
  await mkdir(outreachRoot, { recursive: true });
  await mkdir(auditRoot, { recursive: true });
  for (const code of speakers) await mkdir(join(voiceRoot, code), { recursive: true });
}
const inviteFile = join(state, 'invites.json');
if (!hosted) {
  try {
    await writeFile(inviteFile, JSON.stringify(Object.fromEntries(speakers.map(code => [code, randomBytes(24).toString('base64url')]))), { flag: 'wx', mode: 0o600 });
  } catch (error) { if (error.code !== 'EEXIST') throw error; }
}
let invitations = {};
if (!hosted) invitations = JSON.parse(await readFile(inviteFile, 'utf8'));
else {
  try { invitations = JSON.parse(process.env.MONG_LEGACY_INVITES || '{}'); }
  catch { console.warn('Optional legacy invitations are unavailable.'); }
}
async function loadKey(file) {
  const path = join(state, file);
  try { await writeFile(path, randomBytes(24).toString('base64url'), { flag: 'wx', mode: 0o600 }); }
  catch (error) { if (error.code !== 'EEXIST') throw error; }
  return (await readFile(path, 'utf8')).trim();
}
const joinKey = hosted ? process.env.MONG_JOIN_KEY : await loadKey('join-key.txt');
const adminKey = hosted ? process.env.MONG_ADMIN_KEY : await loadKey('admin-key.txt');
const auditorKey = hosted ? undefined : await loadKey('auditor-key.txt');
const tokenPattern = /^[A-Za-z0-9_-]{32}$/u;
const recordingName = /^READ_(?:CORE|EXT|NEW)_\d{3,}\.wav$/u;
const backupKey = /^(?:nguoi-thu\/CB(?:0[1-3]|-[a-f0-9]{20})\.json|hoi-phuc\/[a-f0-9]{64}\.json|ban-thu\/CB(?:0[1-3]|-[a-f0-9]{20})\/READ_(?:CORE|EXT|NEW)_\d{3,}\.wav|kich-ban-bo-sung\.json|tuyen-truyen\/[a-z-]+(?:-[a-f0-9]{20}\.(?:wav|mp3)|\.json))$/u;
const digest = value => createHash('sha256').update(value).digest('hex');
const reviewFile = /^(?<clip>(?<code>CB(?:0[1-3]|-[a-f0-9]{20}))_(?<id>READ_(?:CORE|EXT|NEW)_\d{3,}))_(?<reviewerId>[a-f0-9]{32})\.json$/u;
const reviewPrefix = 'duyet-ban-thu/';
const isBackupKey = key => backupKey.test(key) || (key.startsWith(reviewPrefix) && reviewFile.test(key.slice(reviewPrefix.length)));
const participantCode = key => 'CB-' + digest(key).slice(0, 20);
const recoveryAttempts = new Map();
const identityName = name => name.trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
  .replace(/đ/gu, 'd').replace(/\s+/gu, ' ');
const shortPin = (code, secret, attempt) => String(createHmac('sha256', secret)
  .update('pin:' + code + ':' + attempt).digest().readUInt32BE() % 10000).padStart(4, '0');
const recoveryPath = (name, pin, secret) => join(recoveryRoot, createHmac('sha256', secret)
  .update(JSON.stringify([identityName(name), pin])).digest('hex') + '.json');
const resumeToken = (code, secret) => code.slice(3) + createHmac('sha256', secret)
  .update('resume:' + code).digest('base64url').slice(0, 12);

async function registerRecovery(profile, secret) {
  if (!profile || !secret) return null;
  const entry = JSON.stringify({ code: profile.code });
  for (let retry = 0; retry < 8; retry++) {
    const pin = shortPin(profile.code, secret, retry);
    const path = recoveryPath(profile.name, pin, secret);
    const previous = await readData(path, 'utf8').catch(error => {
      if (error.code !== 'ENOENT') throw error;
      return '';
    });
    if (previous === entry) return pin;
    if (previous) continue;
    if (!hosted) { await writeAtomic(path, entry); return pin; }
    const saved = await blobs().set(blobKey(path), entry, { onlyIfNew: true });
    if (saved.modified || await readData(path, 'utf8') === entry) return pin;
  }
  return null;
}

async function limitRecovery(scope, value, secret, limit, minutes) {
  const id = createHmac('sha256', secret).update(JSON.stringify([scope, value])).digest('hex');
  const key = 'gioi-han-dang-nhap/' + id;
  const blocked = () => httpError(429, `Bạn đã thử nhiều lần. Hãy thử lại sau ${minutes} phút.`);
  for (let retry = 0; retry < 5; retry++) {
    const now = Date.now();
    if (!hosted) {
      for (const [entryKey, entry] of recoveryAttempts) if (entry.until <= now) recoveryAttempts.delete(entryKey);
    }
    const current = hosted ? await blobs().getWithMetadata(key, { type: 'json' }) : null;
    const previous = hosted ? current?.data : recoveryAttempts.get(key);
    const active = previous?.until > now ? previous : { count: 0, until: now + minutes * 60000 };
    if (active.count >= limit) throw blocked();
    const next = { count: active.count + 1, until: active.until };
    if (!hosted) {
      recoveryAttempts.set(key, next);
      return;
    }
    const result = await blobs().setJSON(key, next, current ? { onlyIfMatch: current.etag } : { onlyIfNew: true });
    if (result.modified) return;
  }
  throw blocked();
}

async function recover(req, credentials) {
  if (req.headers['content-type']?.split(';')[0].trim().toLowerCase() !== 'application/json') {
    throw httpError(415, 'Hãy mở trang thu âm để đăng nhập.');
  }
  let input;
  try { input = JSON.parse((await body(req, 4096)).toString('utf8')); }
  catch (error) { if (error.status) throw error; throw httpError(400, 'Chưa đọc được thông tin thu tiếp.'); }
  const { name, pin } = input || {};
  const failed = () => httpError(401, 'Tên hoặc mã thu tiếp chưa đúng.');
  if (typeof name !== 'string' || name.length > 80 || !identityName(name) ||
      typeof pin !== 'string' || !/^\d{4}$/u.test(pin) ||
      !credentials.admin) throw failed();
  const address = hosted ? req.clientAddress : req.socket?.remoteAddress;
  await limitRecovery('address', address || 'unknown', credentials.admin, 20, 10);
  await limitRecovery('name', identityName(name), credentials.admin, 6, 30);
  const path = recoveryPath(name, pin, credentials.admin);
  const record = await readData(path, 'utf8').then(JSON.parse).catch(error => {
    if (error.code !== 'ENOENT') throw error;
    return null;
  });
  if (!record) throw failed();
  const profile = await profileFor(record.code);
  if (!profile || identityName(profile.name) !== identityName(name)) throw failed();
  const key = speakers.includes(record.code) ? credentials.legacy?.[record.code] : resumeToken(record.code, credentials.admin);
  if (!key) throw failed();
  return { key };
}

function keyFrom(req) {
  return req.headers.authorization?.match(/^Bearer ([A-Za-z0-9_-]{32})$/u)?.[1];
}
function checkKey(key, expected) {
  return !!key && !!expected && key.length === expected.length && timingSafeEqual(Buffer.from(key), Buffer.from(expected));
}
const blobKey = path => relative(join(state, 'data'), path).split(sep).join('/');
const blobs = () => cloudData.store();
async function requestCredentials() {
  if (!hosted) return { admin: adminKey, auditor: auditorKey, join: joinKey, legacy: invitations };
  const admin = process.env.MONG_ADMIN_KEY?.trim();
  const configuredAuditor = process.env.MONG_AUDITOR_KEY?.trim();
  const auditor = tokenPattern.test(configuredAuditor || '') ? configuredAuditor : admin &&
    createHmac('sha256', admin).update('loiban/auditor-key/v1').digest('base64url').slice(0, 32);
  return { admin, join: process.env.MONG_JOIN_KEY?.trim(), auditor, legacy: invitations };
}
async function readData(path, encoding) {
  if (!hosted) return readFile(path, encoding);
  const data = await blobs().get(blobKey(path), { type: encoding ? 'text' : 'arrayBuffer' });
  if (data === null) throw Object.assign(Error('Missing saved item'), { code: 'ENOENT' });
  return typeof data === 'string' ? data : Buffer.from(data);
}
async function listData(path) {
  if (!hosted) return readdir(path);
  const prefix = blobKey(path) + '/';
  const rows = await blobs().list({ prefix });
  return rows.blobs.map(item => item.key.slice(prefix.length)).filter(name => !name.includes('/'));
}
async function readBatches() {
  try { return JSON.parse(await readData(batchFile, 'utf8')); }
  catch (error) { if (error.code !== 'ENOENT') throw error; return []; }
}
async function loadDeck(batches = null) {
  const { prompts: seed } = hosted ? cloudData.deck : JSON.parse(await readFile(join(here, 'deck.json'), 'utf8'));
  const added = batches ?? await readBatches();
  const prompts = [...seed, ...added.flatMap(entry => entry.prompts)];
  const version = digest(JSON.stringify(prompts)).slice(0, 12);
  return { prompts, version };
}
function orderFor(key, prompts) {
  return prompts.map(row => ({ ...row, batch: row.batch ?? 1 })).map(prompt => ({
    prompt, rank: createHmac('sha256', key).update(prompt.id).digest('hex'),
  })).sort((a, b) => a.prompt.batch - b.prompt.batch || a.rank.localeCompare(b.rank)).map(entry => entry.prompt);
}
function httpError(status, message) { return Object.assign(Error(message), { status }); }
async function body(req, limit) {
  const chunks = [];
  let length = 0;
  for await (const chunk of req) {
    length += chunk.length;
    if (length > limit) throw httpError(413, 'Tệp quá lớn. Hãy thu một câu mỗi lần.');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks);
}
async function readProfile(req) {
  let input;
  try { input = JSON.parse((await body(req, 4096)).toString('utf8')); }
  catch (error) { if (error.status) throw error; throw httpError(400, 'Không đọc được thông tin người thu.'); }
  const name = typeof input?.name === 'string' ? input.name.trim().normalize('NFC') : '';
  const gender = input?.gender;
  const dialect = ['', 'mong-do', 'mong-lenh', 'other'].includes(input?.dialect) ? input.dialect : '';
  const dialectOther = dialect === 'other' && typeof input.dialectOther === 'string'
    ? input.dialectOther.trim().normalize('NFC') : '';
  if (!name || name.length > 80 || !['Nam', 'Nữ', 'Khác', 'Không muốn ghi'].includes(gender) || input.consent !== true) {
    throw httpError(400, 'Hãy điền tên, chọn giới tính và xác nhận đồng ý thu âm.');
  }
  if (dialectOther.length > 80 || /[\p{Cc}\p{Cf}]/u.test(dialectOther)) {
    throw httpError(400, 'Hãy viết cách gọi giọng Mông trong một dòng, tối đa 80 ký tự.');
  }
  return { name, gender, dialect, ...(dialectOther && { dialectOther }),
    consent: true, key: input.key, updatedAt: new Date().toISOString() };
}
async function profileFor(code) {
  try { return JSON.parse(await readData(join(profileRoot, code + '.json'), 'utf8')); }
  catch (error) { if (error.code !== 'ENOENT') throw error; return null; }
}
async function writeAtomic(path, payload) {
  if (hosted) return blobs().set(blobKey(path), typeof payload === 'string' ? payload : new Blob([payload]),
    { metadata: { modifiedAt: Date.now() } });
  const tmp = path + '.' + randomBytes(8).toString('hex') + '.pending';
  await writeFile(tmp, payload, { mode: 0o600, flag: 'wx' });
  await rename(tmp, path);
}

const promptKey = ({vi, mvn}) => JSON.stringify([vi, mvn].map(value =>
  value.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').trim()));
let batchWrite = Promise.resolve();
async function appendBatch(req) {
  let submitted;
  try { submitted = JSON.parse((await body(req, 450000)).toString('utf8')); }
  catch (error) { if (error.status) throw error; throw httpError(400, 'Không đọc được đợt câu mới.'); }
  const clean = value => typeof value === 'string' ? value.normalize('NFC').trim().replace(/\s+/gu, ' ') : '';
  const topic = clean(submitted?.topic);
  if (!topic || topic.length > 80 || !Array.isArray(submitted?.pairs) || !submitted.pairs.length ||
      submitted.pairs.length > 100) {
    throw httpError(400, 'Nhập tên chủ đề và từ 1 đến 100 cặp câu.');
  }
  const rows = submitted.pairs.map((pair, index) => {
    const vi = clean(pair?.vi), mvn = clean(pair?.mvn);
    if (!vi || !mvn || vi.length > 320 || mvn.length > 320 || /[\p{Cc}\p{Cf}]/u.test(vi + mvn)) {
      throw httpError(400, 'Dòng ' + (index + 1) + ' cần có đủ hai câu, mỗi câu tối đa 320 ký tự.');
    }
    return { topic, vi, mvn, ...(submitted.service === true ? { priority: 'service' } : {}) };
  });
  const fingerprint = digest(JSON.stringify(rows));
  const work = batchWrite.then(async () => {
    const snapshot = hosted ? await blobs().getWithMetadata(blobKey(batchFile), { type: 'json' }) : null;
    const batches = hosted ? snapshot?.data || [] : await readBatches();
    const existing = batches.find(entry => entry.fingerprint === fingerprint);
    if (existing) return { batch: existing.batch, added: existing.prompts.length };
    const { prompts } = await loadDeck(batches);
    const used = new Set(prompts.map(promptKey));
    for (const [i, row] of rows.entries()) {
      const key = promptKey(row);
      if (used.has(key)) throw httpError(409, 'Cặp câu ở dòng ' + (i + 1) + ' đã có trong kịch bản.');
      used.add(key);
    }
    const batch = Math.max(1, ...prompts.map(row => row.batch ?? 1)) + 1;
    const lastId = Math.max(999, ...prompts.map(row => Number(row.id.split('_').at(-1)) || 0));
    const added = rows.map((row, i) => ({ ...row, id: 'READ_NEW_' + (lastId + i + 1), batch }));
    const next = [...batches, { batch, fingerprint, prompts: added }];
    if (hosted) {
      const result = await blobs().setJSON(blobKey(batchFile), next,
        snapshot ? { onlyIfMatch: snapshot.etag } : { onlyIfNew: true });
      if (!result.modified) throw httpError(409, 'Kịch bản vừa được người khác cập nhật. Bấm thêm đợt lại.');
    } else await writeAtomic(batchFile, JSON.stringify(next, null, 2) + '\n');
    return { batch, added: added.length };
  });
  batchWrite = work.catch(() => {});
  return work;
}

async function publishedOutreach(id) {
  try { return JSON.parse(await readData(join(outreachRoot, id + '.json'), 'utf8')); }
  catch (error) { if (error.code !== 'ENOENT') throw error; return null; }
}

async function listOutreach(includeDrafts) {
  return (await Promise.all(outreachDrafts().map(async draft => {
    const approved = await publishedOutreach(draft.id);
    if (!approved) return includeDrafts ? { ...draft, ready: false } : null;
    const ready = { id: draft.id, title: draft.title, vi: approved.vi, mvn: approved.mvn,
      version: approved.version, audioUrl: '/api/outreach/audio/' + draft.id + '/' + approved.version };
    return includeDrafts ? { ...ready, ready: true, source: draft.source, approvedBy: approved.approvedBy } : ready;
  }))).filter(Boolean);
}

async function recordedFiles(folder) {
  const files = await listData(folder).catch(error => {
    if (error.code !== 'ENOENT') throw error;
    return [];
  });
  return files.filter(name => recordingName.test(name));
}

async function progress(includeDetails) {
  const { prompts, version } = await loadDeck();
  const ids = new Set(prompts.map(row => row.id));
  const profiles = (await listData(profileRoot)).filter(file => /^CB(?:0[1-3]|-[a-f0-9]{20})\.json$/u.test(file));
  const users = await Promise.all(profiles.map(async file => {
    const code = file.slice(0, -5);
    const folder = join(voiceRoot, code);
    const records = await recordedFiles(folder);
    const counts = { recorded: records.length, completed: records.filter(name => ids.has(name.slice(0, -4))).length };
    if (!includeDetails) return counts;
    const profile = await profileFor(code);
    const stamps = await Promise.all(records.map(name => hosted
      ? blobs().getMetadata(blobKey(join(folder, name))).then(item => item?.metadata.modifiedAt || 0)
      : stat(join(folder, name)).then(info => info.mtimeMs)));
    const lastRecording = stamps.length ? new Date(Math.max(...stamps)).toISOString() : null;
    return { code, name: profile.name, gender: profile.gender, dialect: profile.dialect,
      dialectOther: profile.dialectOther, lastRecording, ...counts };
  }));
  if (!includeDetails) return { total: prompts.length, participants: users.length,
    recorded: users.reduce((sum, user) => sum + user.recorded, 0) };
  return { version, total: prompts.length, users, outreach: await listOutreach(true), outreachMaxBytes };
}

async function adminRecording(res, code, id) {
  const folder = join(voiceRoot, code);
  if (!id) {
    const { prompts } = await loadDeck();
    const byId = new Map(prompts.map(row => [row.id, row]));
    const files = await recordedFiles(folder);
    return json(res, 200, files.sort().map(file => {
      const promptId = file.slice(0, -4);
      const prompt = byId.get(promptId);
      return { id: promptId, vi: prompt?.vi, mvn: prompt?.mvn, topic: prompt?.topic, mvnNeedsReview: prompt?.mvnNeedsReview };
    }));
  }
  const { audio, metadata } = await readOriginalRecording(code, id);
  return sendRecording(res, audio, metadata);
}

async function readOriginalRecording(code, id) {
  const folder = join(voiceRoot, code);
  const path = join(folder, id + '.wav');
  try {
    let audio;
    let metadata;
    if (hosted) {
      const stored = await blobs().getWithMetadata(blobKey(path), { type: 'arrayBuffer' });
      if (!stored) throw httpError(404, 'Không tìm thấy bản thu.');
      audio = Buffer.from(stored.data);
      metadata = stored.metadata?.promptId === id ? stored.metadata : null;
    } else {
      const [wav, saved] = await Promise.all([readData(path),
        readData(join(folder, id + '.json'), 'utf8').then(JSON.parse).catch(error => {
          if (error.code !== 'ENOENT') throw error;
          return null;
        })]);
      audio = wav;
      metadata = saved?.promptId === id && saved.wavSha256 === digest(audio) ? saved : null;
    }
    return { audio, metadata };
  } catch (error) {
    if (error.code === 'ENOENT') throw httpError(404, 'Không tìm thấy bản thu.');
    throw error;
  }
}

function sendRecording(res, audio, metadata) {
  res.writeHead(200, { ...headers('audio/wav'), 'Content-Length': audio.length,
    ...(metadata?.speechMode === 'free' && { 'X-Mong-Speech-Mode': 'free' }),
    ...(typeof metadata?.text === 'string' && metadata.text.length > 0 && metadata.text.length <= 320 && { 'X-Mvn-Transcript': encodeURIComponent(metadata.text) }) });
  return res.end(audio);
}

const auditPath = (code, id, reviewerId) => join(auditRoot, `${code}_${id}_${reviewerId}.json`);

function readAuditor(req) {
  let name;
  try { name = decodeURIComponent(req.headers['x-mong-reviewer'] || '').normalize('NFC').trim().replace(/ +/gu, ' '); }
  catch { throw httpError(422, 'Tên người duyệt không hợp lệ.'); }
  if (!name || name.length > 80 || !/\p{L}/u.test(name) || /[\p{Cc}\p{Cf}]/u.test(name)) {
    throw httpError(422, 'Nhập tên người duyệt, tối đa 80 ký tự.');
  }
  return { name, id: digest(name.toLocaleLowerCase('vi')).slice(0, 32) };
}

async function readAudit(path) {
  if (hosted) {
    const item = await blobs().getWithMetadata(blobKey(path), { type: 'json' });
    return item ? { record: item.data, etag: item.etag } : {};
  }
  try { return { record: JSON.parse(await readData(path, 'utf8')) }; }
  catch (error) { if (error.code !== 'ENOENT') throw error; return {}; }
}

async function auditQueue(reviewer) {
  const [{ prompts }, profiles, reviews] = await Promise.all([loadDeck(), listData(profileRoot), listData(auditRoot)]);
  const byId = new Map(prompts.map(row => [row.id, row]));
  const counts = new Map();
  const reviewed = new Set();
  for (const name of reviews) {
    const match = reviewFile.exec(name)?.groups;
    if (!match) continue;
    counts.set(match.clip, (counts.get(match.clip) || 0) + 1);
    if (match.reviewerId === reviewer.id) reviewed.add(match.clip);
  }
  const users = profiles.filter(name => /^CB(?:0[1-3]|-[a-f0-9]{20})\.json$/u.test(name));
  return (await Promise.all(users.sort().map(async name => {
    const code = name.slice(0, -5);
    const recordings = await recordedFiles(join(voiceRoot, code));
    return recordings.sort().map(file => {
      const id = file.slice(0, -4);
      const prompt = byId.get(id);
      const key = `${code}_${id}`;
      return { code, id, vi: prompt?.vi, topic: prompt?.topic, reviewed: reviewed.has(key), opinions: counts.get(key) || 0 };
    });
  }))).flat();
}

function auditSummary(record, reviewerId) {
  return record ? { revision: record.revision, reviewedAt: record.reviewedAt, text: record.text,
    replacement: Boolean(record.replacement), decision: record.decision, note: record.note,
    reviewer: record.reviewer, reviewerId } : null;
}

async function getOpinions(code, id, sourceSha256) {
  const prefix = `${code}_${id}_`;
  const files = hosted
    ? (await blobs().list({ prefix: `${blobKey(auditRoot)}/${prefix}` })).blobs.map(({ key }) => key.split('/').at(-1))
    : await listData(auditRoot);
  const matches = files.filter(file => file.startsWith(prefix) && reviewFile.test(file));
  const opinions = await Promise.all(matches.map(async file => {
    const { record } = await readAudit(join(auditRoot, file));
    return record?.sourceSha256 === sourceSha256 ? auditSummary(record, reviewFile.exec(file).groups.reviewerId) : null;
  }));
  return opinions.filter(Boolean).sort((a, b) => a.reviewer.localeCompare(b.reviewer, 'vi'));
}

async function adminAudits() {
  const [{ prompts }, files] = await Promise.all([loadDeck(), listData(auditRoot)]);
  const byId = new Map(prompts.map(row => [row.id, row]));
  const checks = files.map(file => reviewFile.exec(file)).filter(Boolean);
  const rows = await Promise.all(checks.map(async match => {
    const { code, id, reviewerId } = match.groups;
    const [file] = match;
    const path = join(auditRoot, file);
    const cached = hosted ? (await blobs().getMetadata(blobKey(path)))?.metadata?.summary : null;
    const entry = cached || auditSummary((await readAudit(path)).record, reviewerId);
    if (!entry) return null;
    const prompt = byId.get(id);
    return { ...entry, code, id, vi: prompt?.vi, topic: prompt?.topic };
  }));
  return rows.filter(Boolean).sort((a, b) => b.reviewedAt.localeCompare(a.reviewedAt));
}

async function reviewedRecording(original, code, id, reviewerId) {
  const { record } = await readAudit(auditPath(code, id, reviewerId));
  if (!record?.replacement || record.sourceSha256 !== digest(original.audio)) {
    throw httpError(404, 'Không tìm thấy bản thu thay thế.');
  }
  return Buffer.from(record.replacement.wav, 'base64');
}

async function saveAudit(req, code, id, original, reviewer) {
  const payload = await body(req, 1600000);
  let input;
  try { input = JSON.parse(payload); } catch { throw httpError(400, 'Dữ liệu duyệt không hợp lệ.'); }
  const decision = input?.decision;
  if (!['accepted', 'corrected', 'needs_work'].includes(decision)) throw httpError(422, 'Hãy chọn kết quả duyệt.');
  const text = typeof input.text === 'string' ? input.text.trim().normalize('NFC').replace(/\s+/gu, ' ') : '';
  const note = typeof input.note === 'string' ? input.note.trim().normalize('NFC').replace(/\s+/gu, ' ') : '';
  if ((decision !== 'needs_work' && !text) || text.length > 320 || /[\p{Cc}\p{Cf}]/u.test(text)) {
    throw httpError(422, 'Câu Mông cần có từ 1 đến 320 ký tự.');
  }
  if (note.length > 400 || /[\p{Cc}\p{Cf}]/u.test(note)) throw httpError(422, 'Ghi chú tối đa 400 ký tự.');
  const sourceSha256 = digest(original.audio);
  if (input.sourceSha256 !== sourceSha256) throw httpError(409, 'Bản gốc đã đổi. Hãy mở lại bản thu.');
  let replacement;
  if (input.replacement !== undefined) {
    if (typeof input.replacement !== 'string' || !/^[A-Za-z0-9+/]+={0,2}$/u.test(input.replacement)) {
      throw httpError(400, 'Bản thu thay thế không hợp lệ.');
    }
    const wav = Buffer.from(input.replacement, 'base64');
    wavDuration(wav);
    replacement = { wav: wav.toString('base64'), sha256: digest(wav) };
  }
  const path = auditPath(code, id, reviewer.id);
  const conflict = () => httpError(409, 'Đã có người lưu bản duyệt khác. Hãy mở lại bản thu.');
  const commit = async () => {
    const { record: last, etag } = await readAudit(path);
    if (input.revision !== (last?.revision ?? null)) throw conflict();
    const voice = replacement || (input.keepReplacement === true && last?.sourceSha256 === sourceSha256 && last.replacement);
    const record = { revision: randomBytes(12).toString('hex'), sourceSha256, text, decision, note, reviewer: reviewer.name,
      reviewedAt: new Date().toISOString(), ...(voice && { replacement: voice }) };
    if (hosted) {
      if (last && !etag) throw conflict();
      const condition = last ? { onlyIfMatch: etag } : { onlyIfNew: true };
      const saved = await blobs().setJSON(blobKey(path), record, {
        ...condition, metadata: { summary: auditSummary(record, reviewer.id) },
      });
      if (!saved.modified) throw conflict();
    } else await writeAtomic(path, JSON.stringify(record));
    return auditSummary(record, reviewer.id);
  };
  return hosted ? commit() : withFileLock(path, commit);
}

async function handleAudit(req, res, url, path) {
  const reviewer = readAuditor(req);
  if (req.method === 'GET' && path === '/api/auditor/queue') return json(res, 200, {
    reviewerId: reviewer.id, rows: await auditQueue(reviewer),
  });
  const clip = /^\/api\/auditor\/recordings\/(CB(?:0[1-3]|-[a-f0-9]{20}))\/(READ_(?:CORE|EXT|NEW)_\d{3,})(\/audio)?$/u.exec(path);
  if (!clip) throw httpError(404, 'Không tìm thấy thao tác duyệt.');
  const [, code, id, isAudio] = clip;
  const original = await readOriginalRecording(code, id);
  if (req.method === 'GET' && isAudio) {
    const owner = url.searchParams.get('reviewer');
    if (!owner) return sendRecording(res, original.audio);
    if (!/^[a-f0-9]{32}$/u.test(owner)) throw httpError(404, 'Không tìm thấy bản thu thay thế.');
    return sendRecording(res, await reviewedRecording(original, code, id, owner));
  }
  if (req.method === 'GET' && !isAudio) {
    const sourceSha256 = digest(original.audio);
    return json(res, 200, { text: original.metadata?.text || '', sourceSha256,
      opinions: await getOpinions(code, id, sourceSha256) });
  }
  if (req.method === 'PUT' && !isAudio) return json(res, 200, await saveAudit(req, code, id, original, reviewer));
  throw httpError(405, 'Không hỗ trợ thao tác này.');
}
function wavDuration(wav) {
  if (wav.length < 44 || wav.toString('ascii', 0, 4) !== 'RIFF' || wav.readUInt32LE(4) !== wav.length - 8 ||
      wav.toString('ascii', 8, 16) !== 'WAVEfmt ' || wav.readUInt32LE(16) !== 16 || wav.readUInt16LE(20) !== 1 ||
      wav.readUInt16LE(22) !== 1 || wav.readUInt32LE(24) !== 16000 || wav.readUInt16LE(34) !== 16 ||
      wav.toString('ascii', 36, 40) !== 'data' || wav.readUInt32LE(40) !== wav.length - 44 || wav.length % 2 !== 0) {
    throw httpError(400, 'Bản thu không đúng định dạng WAV. Hãy thu lại.');
  }
  const seconds = (wav.length - 44) / 32000;
  if (seconds < 0.55 || seconds > 35) throw httpError(400, 'Hãy thu một câu dài từ 1 đến 35 giây.');
  let peak = 0;
  for (let i = 44; i < wav.length; i += 2) peak = Math.max(peak, Math.abs(wav.readInt16LE(i)));
  if (peak < 100) throw httpError(400, 'Bản thu quá nhỏ. Đưa điện thoại gần hơn rồi thử lại.');
  return seconds;
}

let runningCopy = false;
function syncDrive() {
  if (runningCopy) return;
  // The setup command creates this particular root-scoped remote under the account owner.
  const sync = async () => {
    const exe = (await readFile(join(state, 'rclone-path.txt'), 'utf8')).trim();
    await stat(join(state, 'drive-ready'));
    const privateFolder = (await readFile(join(state, 'drive-private'), 'utf8')).trim();
    if (!/^[A-Za-z0-9_-]{10,}$/u.test(privateFolder)) return false;
    return new Promise(resolve => {
      const proc = spawn(exe, ['--config', join(state, 'drive.conf'), 'copy', join(state, 'data'),
        'monglink-drive:', '--drive-root-folder-id', privateFolder, '--exclude', '*.pending', '--transfers', '2',
        '--retries', '2', '--contimeout', '10s', '--timeout', '30s'],
        { windowsHide: true, stdio: 'ignore' });
      proc.once('error', () => resolve(false));
      proc.once('exit', code => resolve(code === 0));
    });
  };
  runningCopy = true;
  sync().then(ok => {
    if (ok) return writeFile(join(state, 'drive-synced-at'), new Date().toISOString() + '\n');
  }).catch(() => {}).finally(() => { runningCopy = false; });
}

async function publishOutreach(id, req) {
  const packet = await body(req, outreachMaxBytes + 8192);
  const boundary = packet.indexOf(10);
  if (boundary < 1 || boundary > 8192) throw httpError(400, 'Thông tin bài tuyên truyền không hợp lệ.');
  let input;
  try { input = JSON.parse(packet.toString('utf8', 0, boundary)); }
  catch { throw httpError(400, 'Không đọc được thông tin bài tuyên truyền.'); }
  const clean = value => typeof value === 'string' ? value.trim().normalize('NFC') : '';
  const vi = clean(input?.vi), mvn = clean(input?.mvn), approvedBy = clean(input?.approvedBy);
  if (!vi || vi.length > 3000 || !mvn || mvn.length > 3000 || !approvedBy || approvedBy.length > 100 ||
      input.confirmed !== true) {
    throw httpError(400, 'Cần bài song ngữ, tên người Mông đã duyệt và xác nhận bản thu đã được đối chiếu.');
  }
  const wav = packet.subarray(boundary + 1);
  const riff = wav.subarray(0, 4).toString('ascii');
  const type = riff === 'RIFF' && wav.subarray(8, 12).toString('ascii') === 'WAVE' ? 'audio/wav'
    : (wav.subarray(0, 3).toString('ascii') === 'ID3' || (wav[0] === 0xff && (wav[1] & 0xe0) === 0xe0)) ? 'audio/mpeg'
    : '';
  if (wav.length < 1000 || wav.length > outreachMaxBytes || !type) {
    throw httpError(415, 'Chọn bản thu MP3 hoặc WAV, dung lượng tối đa ' + (outreachMaxBytes / 1024 ** 2) + ' MB.');
  }
  const version = digest(JSON.stringify({ vi, mvn, approvedBy, type, hash: digest(wav) })).slice(0, 20);
  await writeAtomic(join(outreachRoot, id + '-' + version + (type === 'audio/wav' ? '.wav' : '.mp3')), wav);
  await writeAtomic(join(outreachRoot, id + '.json'), JSON.stringify({ vi, mvn, approvedBy, type, version,
    approvedAt: new Date().toISOString() }) + '\n');
  return { id, version };
}
if (!hosted) {
  setInterval(syncDrive, 30000).unref();
  syncDrive();
}

function headers(type) {
  return { 'Content-Type': type, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer', 'Permissions-Policy': 'microphone=(self), camera=(), geolocation=()',
    'Content-Security-Policy': "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; media-src 'self' blob:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'" };
}
function json(res, status, value) {
  res.writeHead(status, headers('application/json; charset=utf-8')); res.end(JSON.stringify(value));
}
const locks = new Map();
async function withFileLock(path, work) {
  const previous = locks.get(path) || Promise.resolve();
  const pending = previous.catch(() => {}).then(work);
  locks.set(path, pending);
  try { return await pending; } finally { if (locks.get(path) === pending) locks.delete(path); }
}

async function saveVoice(code, prompt, wav, text, speechMode) {
  const path = join(voiceRoot, code, prompt.id + '.wav');
  const transcriptPath = join(voiceRoot, code, prompt.id + '.json');
  const wavHash = digest(wav);
  const metadata = { promptId: prompt.id, text, wavSha256: wavHash, ...(speechMode && { speechMode }) };
  if (hosted) {
    const key = blobKey(path);
    const saved = await blobs().set(key, new Blob([wav]), { onlyIfNew: true,
      metadata: { ...metadata, modifiedAt: Date.now() } });
    if (saved.modified) return;
    const existing = await blobs().getMetadata(key);
    if (existing?.metadata.wavSha256 === wavHash && existing.metadata.text === text && existing.metadata.speechMode === speechMode) return;
    throw httpError(409, 'Câu này đã được lưu. Hãy tải lại để tiếp tục.');
  }
  const previous = locks.get(path) || Promise.resolve();
  const pending = previous.catch(() => {}).then(async () => {
    try {
      const saved = await readFile(path);
      const transcript = await readFile(transcriptPath, 'utf8').then(JSON.parse).catch(error => {
        if (error.code !== 'ENOENT') throw error;
        return null;
      });
      if (digest(saved) !== wavHash || (transcript?.text ?? prompt.mvn) !== text || transcript?.speechMode !== speechMode) {
        throw httpError(409, 'Câu này đã được lưu. Hãy tải lại để tiếp tục.');
      }
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
      await writeAtomic(transcriptPath, JSON.stringify(metadata) + '\n');
      await writeAtomic(path, wav);
    }
  });
  locks.set(path, pending);
  try { await pending; } finally { if (locks.get(path) === pending) locks.delete(path); }
}
export async function handleRequest(req, res) {
  try {
    const url = new URL(req.url, 'http://localhost');
    const path = url.pathname.replace(/^\/\.netlify\/functions\/recorder(?=\/)/u, '/api');
    if (req.method === 'GET' && path === '/quan-ly') {
      res.writeHead(301, { Location: '/admin' });
      return res.end();
    }
    const asset = Object.hasOwn(publicFiles, path) && publicFiles[path];
    if (req.method === 'GET' && asset) {
      res.writeHead(200, headers(asset[1])); res.end(await readFile(join(here, asset[0]))); return;
    }
    if (!path.startsWith('/api/')) return json(res, 404, { error: 'Không tìm thấy trang.' });
    if (req.method === 'GET' && path === '/api/progress') return json(res, 200, await progress(false));
    const key = keyFrom(req);
    const credentials = key || path === '/api/recover' || path === '/api/enroll' ? await requestCredentials() : {};
    if (req.method === 'POST' && path === '/api/recover') {
      return json(res, 200, await recover(req, credentials));
    }
    if (path.startsWith('/api/auditor/')) {
      if (!checkKey(key, credentials.auditor) && !checkKey(key, credentials.admin)) {
        throw httpError(401, 'Cần mã duyệt bản thu.');
      }
      return await handleAudit(req, res, url, path);
    }
    if (path.startsWith('/api/admin/')) {
      if (!checkKey(key, credentials.admin)) throw httpError(401, 'Cần mã quản lý riêng.');
      if (req.method === 'GET' && path === '/api/admin/progress') return json(res, 200, await progress(true));
      if (req.method === 'GET' && path === '/api/admin/auditor-key') return json(res, 200, { key: credentials.auditor });
      if (req.method === 'GET' && path === '/api/admin/audits') return json(res, 200, await adminAudits());
      const audited = path.match(/^\/api\/admin\/audit-audio\/(CB(?:0[1-3]|-[a-f0-9]{20}))\/(READ_(?:CORE|EXT|NEW)_\d{3,})\/([a-f0-9]{32})$/u);
      if (req.method === 'GET' && audited) {
        const [, code, id, reviewerId] = audited;
        const audio = await reviewedRecording(await readOriginalRecording(code, id), code, id, reviewerId);
        return sendRecording(res, audio);
      }
      const recording = path.match(/^\/api\/admin\/recordings\/(CB(?:0[1-3]|-[a-f0-9]{20}))(?:\/(READ_(?:CORE|EXT|NEW)_\d{3,}))?$/u);
      if (req.method === 'GET' && recording) return await adminRecording(res, recording[1], recording[2]);
      if (hosted && req.method === 'GET' && path === '/api/admin/backup') {
        const storageKey = url.searchParams.get('file');
        if (!storageKey) {
          const listing = await blobs().list();
          return json(res, 200, listing.blobs.filter(item => isBackupKey(item.key)));
        }
        if (!isBackupKey(storageKey)) throw httpError(404, 'Không tìm thấy tệp.');
        const file = await blobs().getWithMetadata(storageKey, { type: 'arrayBuffer' });
        if (!file) throw httpError(404, 'Không tìm thấy tệp.');
        const etag = file.etag;
        if (etag && req.headers['if-none-match'] === etag) {
          res.writeHead(304, { ETag: etag });
          return res.end();
        }
        res.writeHead(200, { ...headers('application/octet-stream'), ...(etag ? { ETag: etag } : {}),
          'X-Mong-Backup-Metadata': encodeURIComponent(JSON.stringify(file.metadata || {})) });
        return res.end(Buffer.from(file.data));
      }
      if (req.method === 'POST' && path === '/api/admin/batches') return json(res, 200, await appendBatch(req));
      const id = path.match(/^\/api\/admin\/outreach\/([a-z-]+)$/u)?.[1];
      if (req.method === 'PUT' && hasDraft(id)) return json(res, 200, await publishOutreach(id, req));
      throw httpError(404, 'Không tìm thấy thao tác quản lý.');
    }
    if (req.method === 'GET' && path === '/api/outreach') return json(res, 200, await listOutreach(false));
    const requestedAudio = path.match(/^\/api\/outreach\/audio\/([a-z-]+)\/([a-f0-9]{20})$/u);
    if (req.method === 'GET' && requestedAudio) {
      const [, id, version] = requestedAudio;
      const active = hasDraft(id) && await publishedOutreach(id);
      if (active?.version !== version) throw httpError(404, 'Bản thu không còn được phát hành.');
      const audio = await readData(join(outreachRoot, id + '-' + version + (active.type === 'audio/wav' ? '.wav' : '.mp3')));
      const audioHeaders = { ...headers(active.type), 'Accept-Ranges': 'bytes' };
      if (req.headers.range !== undefined) {
        const range = /^bytes=(\d*)-(\d*)$/u.exec(req.headers.range);
        const start = range?.[1] ? Number(range[1]) : Math.max(0, audio.length - Number(range?.[2]));
        const end = range?.[1] && range[2] ? Math.min(Number(range[2]), audio.length - 1) : audio.length - 1;
        if (!range || start > end || start >= audio.length) {
          res.writeHead(416, { ...audioHeaders, 'Content-Range': 'bytes */' + audio.length });
          return res.end();
        }
        res.writeHead(206, { ...audioHeaders, 'Content-Length': end - start + 1,
          'Content-Range': 'bytes ' + start + '-' + end + '/' + audio.length });
        return res.end(audio.subarray(start, end + 1));
      }
      res.writeHead(200, { ...audioHeaders, 'Content-Length': audio.length });
      return res.end(audio);
    }
    if (req.method === 'POST' && path === '/api/enroll') {
      if (req.headers['content-type']?.split(';')[0].trim().toLowerCase() !== 'application/json') {
        throw httpError(415, 'Hãy mở trang thu âm để tạo hồ sơ.');
      }
      const { key: personalKey, ...details } = await readProfile(req);
      if (typeof personalKey !== 'string' || !tokenPattern.test(personalKey) ||
          [credentials.join, credentials.admin, credentials.auditor].some(reserved => checkKey(personalKey, reserved))) {
        throw httpError(400, 'Chưa tạo được mã người thu.');
      }
      const code = participantCode(personalKey);
      if (!hosted) await mkdir(join(voiceRoot, code), { recursive: true });
      const profile = await profileFor(code) || { code, ...details };
      if (!await profileFor(code)) await writeAtomic(join(profileRoot, code + '.json'), JSON.stringify(profile) + '\n');
      return json(res, 200, { code });
    }
    if (!key || [credentials.join, credentials.admin, credentials.auditor].some(reserved => checkKey(key, reserved))) throw httpError(401, 'Hãy mở lại link mời thu âm.');
    const legacy = speakers.find(code => checkKey(key, credentials.legacy?.[code]));
    const recoveredCode = /^[a-f0-9]{20}/u.test(key) ? 'CB-' + key.slice(0, 20) : null;
    const signed = recoveredCode && credentials.admin && checkKey(key, resumeToken(recoveredCode, credentials.admin));
    const code = legacy || (signed ? recoveredCode : participantCode(key));
    const existingProfile = await profileFor(code);
    if (!legacy && !existingProfile) throw httpError(401, 'Bạn cần đăng ký thu âm trước.');
    if (req.method === 'GET' && path === '/api/session') {
      const { prompts, version } = await loadDeck();
      const files = new Set(await listData(join(voiceRoot, code)));
      const recoveryCode = await registerRecovery(existingProfile, credentials.admin);
      return json(res, 200, { code, profile: existingProfile, recoveryCode, version,
        prompts: orderFor(code, prompts).map(({ id, topic, vi, mvn, batch, priority, mvnNeedsReview }) =>
          ({ id, topic, vi, mvn: mvnNeedsReview ? undefined : mvn, mvnNeedsReview, batch, priority, done: files.has(id + '.wav') })) });
    }
    if (req.method === 'POST' && path === '/api/profile') {
      const { key: unused, ...details } = await readProfile(req);
      const profile = { code, ...details };
      await writeAtomic(join(profileRoot, code + '.json'), JSON.stringify(profile, null, 2) + '\n');
      return json(res, 200, { profile, recoveryCode: await registerRecovery(profile, credentials.admin) });
    }
    const id = path.match(/^\/api\/voice\/(READ_(?:CORE|EXT|NEW)_\d{3,})$/u)?.[1];
    if (req.method === 'PUT' && id) {
      const { prompts } = await loadDeck();
      const prompt = prompts.find(row => row.id === id);
      if (!prompt) throw httpError(404, 'Câu này không thuộc gói của bạn.');
      if (!(await profileFor(code))) throw httpError(409, 'Hãy lưu thông tin người thu trước.');
      if (req.headers['content-type'] !== 'audio/wav') throw httpError(415, 'Hãy gửi tệp WAV.');
      const speechMode = req.headers['x-mong-speech-mode'];
      if (speechMode !== undefined && speechMode !== 'free') throw httpError(422, 'Cách thu âm không hợp lệ.');
      let text;
      try {
        const header = req.headers['x-mong-text'];
        text = speechMode === 'free' ? '' : header === undefined && legacy ? prompt.mvn : decodeURIComponent(header || '').trim().normalize('NFC');
      } catch { throw httpError(422, 'Chưa đọc được câu Mông. Hãy kiểm tra lại chữ.'); }
      if (speechMode !== 'free' && (!text || text.length > 320 || /[\p{Cc}\p{Cf}]/u.test(text))) throw httpError(422, 'Câu Mông cần có từ 1 đến 320 ký tự.');
      const wav = await body(req, 1120044);
      const seconds = wavDuration(wav);
      await saveVoice(code, prompt, wav, text, speechMode);
      return json(res, 200, { saved: prompt.id, seconds });
    }
    return json(res, 404, { error: 'Không tìm thấy thao tác.' });
  } catch (error) {
    if (!error.status) console.error('Request failed:', error.code || error.name);
    if (!res.headersSent) json(res, error.status || 500, { error: error.status ? error.message : 'Chưa lưu được. Vui lòng thử lại.' });
    else res.end();
  }
}
if (!hosted && process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const server = createServer(handleRequest);
  server.requestTimeout = 45000;
  server.listen(port, '127.0.0.1', () => console.log(`Recorder loopback port ${server.address().port}`));
}
