import { asWav } from './recording-audio.js';

const get = id => document.getElementById(id);
const sessionKey = 'loiban-auditor';
const rowKey = row => row.code + '/' + row.id;
const decisionLabel = { accepted: 'Đạt', corrected: 'Đã sửa', needs_work: 'Cần xử lý' };
const objectUrls = new Map();
let account, reviewerId, rows = [], active, detail, own, draft, keepReplacement;
let editing = '';
let busy = false, recorder, mic, timer;

function status(id, message, type = '') {
  get(id).textContent = message;
  get(id).className = 'status ' + type;
}

async function request(route, options = {}) {
  const response = await fetch('/api/auditor/' + route, { ...options, headers: {
    Authorization: 'Bearer ' + account.key, 'X-Mong-Reviewer': encodeURIComponent(account.name), ...options.headers,
  } });
  if (response.ok) return response;
  const body = await response.json().catch(() => ({}));
  throw Error(body.error || 'Chưa kết nối được. Hãy thử lại.');
}

function setAudio(id, blob) {
  const player = get(id);
  player.pause();
  if (objectUrls.has(id)) URL.revokeObjectURL(objectUrls.get(id));
  objectUrls.delete(id);
  if (!blob) { player.removeAttribute('src'); player.load(); return; }
  const url = URL.createObjectURL(blob);
  objectUrls.set(id, url);
  player.src = url;
}

function formBusy(value) {
  busy = value;
  for (const id of ['clips', 'only-pending', 'switch', 'file', 'text', 'note', 'use-original',
    'approve', 'edit', 'flag', 'save-review', 'cancel-edit']) {
    get(id).disabled = busy;
  }
  get('record').disabled = busy && recorder?.state !== 'recording';
}

function showEditor(mode = '') {
  editing = mode;
  get('review-actions').hidden = Boolean(mode);
  get('current-text-panel').hidden = mode === 'corrected';
  get('edit-fields').hidden = mode !== 'corrected';
  get('editor-actions').hidden = !mode;
  get('use-original').hidden = mode !== 'corrected';
  get('save-review').textContent = mode === 'corrected' ? 'Lưu bản sửa' : 'Lưu cần xử lý';
}

function renderQueue(selected = '') {
  const pending = rows.filter(row => !row.reviewed);
  const visible = get('only-pending').checked ? pending : rows;
  get('progress').textContent = account.name + ' · Đã duyệt ' + (rows.length - pending.length) + '/' + rows.length + ' bản thu';
  get('clips').replaceChildren(...visible.map(row => new Option(
    (row.reviewed ? '✓ ' : '') + (row.vi || row.id) + ' · ' + row.code.slice(-6) +
    (row.opinions ? ' · ' + row.opinions + ' ý kiến' : ''), rowKey(row),
  )));
  if (visible.some(row => rowKey(row) === selected)) get('clips').value = selected;
  return get('clips').value;
}

async function signIn(next) {
  account = next;
  get('access').querySelector('button').disabled = true;
  status('status', 'Đang tải bản thu…');
  try {
    const result = await (await request('queue')).json();
    reviewerId = result.reviewerId;
    rows = result.rows;
    sessionStorage.setItem(sessionKey, JSON.stringify(account));
    get('access').hidden = true;
    get('queue').hidden = false;
    get('switch').hidden = false;
    status('status', '');
    await openClip(renderQueue());
  } catch (error) {
    sessionStorage.removeItem(sessionKey);
    status('status', error.message, 'error');
  } finally { get('access').querySelector('button').disabled = false; }
}

get('access').onsubmit = event => {
  event.preventDefault();
  void signIn({ name: get('name').value.trim(), key: get('key').value.trim() });
};

get('switch').onclick = () => {
  sessionStorage.removeItem(sessionKey);
  account = undefined;
  active = undefined;
  get('queue').hidden = get('clip').hidden = get('switch').hidden = true;
  for (const id of ['original', 'replacement', 'peer-audio']) setAudio(id, null);
  get('access').hidden = false;
  get('access').reset();
  status('status', '');
  get('name').focus();
};

function route(row, audio = '') { return 'recordings/' + rowKey(row) + audio; }

async function loadAudio(row, id, opinion = '') {
  const result = await request(route(row, '/audio' + (opinion ? '?reviewer=' + opinion : '')));
  const blob = await result.blob();
  if (row === active) setAudio(id, blob);
}

function showOpinions(opinions) {
  get('peer-panel').hidden = !opinions.length;
  get('peer-panel').open = false;
  get('peer-title').textContent = 'Ý kiến đã lưu (' + opinions.length + ')';
  get('peer-audio').hidden = true;
  get('opinions').replaceChildren(...opinions.map(opinion => {
    const entry = document.createElement('li');
    const heading = document.createElement('strong');
    heading.textContent = opinion.reviewer + ' · ' + decisionLabel[opinion.decision];
    entry.append(heading);
    for (const line of [opinion.text, opinion.note]) {
      if (!line) continue;
      const paragraph = document.createElement('p');
      paragraph.textContent = line;
      entry.append(paragraph);
    }
    if (opinion.replacement) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'text-button';
      button.textContent = 'Nghe giọng thay thế';
      button.onclick = async () => {
        const row = active;
        try {
          await loadAudio(row, 'peer-audio', opinion.reviewerId);
          if (row !== active) return;
          get('peer-audio').hidden = false;
          await get('peer-audio').play().catch(() => {});
        } catch (error) { if (row === active) status('opinion-status', error.message, 'error'); }
      };
      entry.append(button);
    }
    return entry;
  }));
}

async function openClip(key) {
  active = rows.find(row => rowKey(row) === key);
  for (const id of ['original', 'replacement', 'peer-audio']) setAudio(id, null);
  get('clip').hidden = true;
  if (!active) {
    status('status', rows.length ? 'Bạn đã xem hết các bản thu hiện có.' : 'Chưa có bản thu.');
    return;
  }
  formBusy(true);
  status('status', 'Đang mở bản thu…');
  try {
    const [result] = await Promise.all([request(route(active)), loadAudio(active, 'original')]);
    detail = await result.json();
    own = detail.opinions.find(opinion => opinion.reviewerId === reviewerId);
    draft = null;
    keepReplacement = Boolean(own?.replacement);
    get('topic').textContent = [active.topic, active.id].filter(Boolean).join(' · ');
    get('prompt').textContent = active.vi || active.id;
    get('text').value = own?.text ?? detail.text;
    get('current-text').textContent = get('text').value || 'Chưa có chữ Mông.';
    get('current-text-label').textContent = own && (own.replacement || own.text !== detail.text)
      ? 'Chữ Mông đã lưu của tôi' : 'Chữ Mông của bản gốc';
    get('note').value = own?.note || '';
    get('file').value = '';
    get('replacement-panel').hidden = !keepReplacement;
    if (keepReplacement) await loadAudio(active, 'replacement', reviewerId);
    showOpinions(detail.opinions);
    showEditor();
    status('status', '');
    status('opinion-status', own ? 'Ý kiến của bạn · ' + decisionLabel[own.decision] : '');
    get('clip').hidden = false;
    get('prompt').focus({ preventScroll: true });
  } catch (error) { status('status', error.message, 'error'); }
  finally { formBusy(false); }
}

get('clips').onchange = () => openClip(get('clips').value);
get('only-pending').onchange = () => openClip(renderQueue(get('clips').value));
get('edit').onclick = () => { showEditor('corrected'); get('text').focus(); };
get('flag').onclick = () => { showEditor('needs_work'); get('note').focus(); };
get('cancel-edit').onclick = async () => {
  await openClip(rowKey(active));
  get('edit').focus();
};

async function prepareAudio(blob) {
  const Audio = window.AudioContext || window.webkitAudioContext;
  if (!Audio || !blob.size || blob.size > 10 * 1024 * 1024) throw Error('Chọn tệp âm thanh dưới 10 MB.');
  const context = new Audio();
  try {
    const wav = await asWav(blob, context);
    if (wav.size < 17644 || wav.size > 1120044) throw Error('Hãy chọn đoạn từ 1 đến 35 giây.');
    draft = wav;
    keepReplacement = false;
    setAudio('replacement', draft);
    get('replacement-panel').hidden = false;
    status('opinion-status', 'Nghe lại bản thay thế rồi lưu ý kiến.');
  } finally { await context.close().catch(() => {}); }
}

get('file').onchange = async () => {
  const file = get('file').files[0];
  if (!file || busy) return;
  formBusy(true);
  try { await prepareAudio(file); }
  catch (error) { status('opinion-status', error.message, 'error'); }
  finally { get('file').value = ''; formBusy(false); }
};

get('use-original').onclick = () => {
  draft = null;
  keepReplacement = false;
  setAudio('replacement', null);
  get('replacement-panel').hidden = true;
};

function finishRecording() {
  clearTimeout(timer);
  mic?.getTracks().forEach(track => track.stop());
  mic = recorder = undefined;
  get('record').textContent = 'Thu lại giọng';
  formBusy(false);
}

get('record').onclick = async () => {
  if (recorder?.state === 'recording') { recorder.stop(); return; }
  if (busy) return;
  formBusy(true);
  try {
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) throw Error('Hãy mở trên Chrome hoặc Safari để thu âm.');
    get('original').pause();
    get('replacement').pause();
    get('peer-audio').pause();
    mic = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } });
    recorder = new MediaRecorder(mic);
    const chunks = [];
    recorder.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    recorder.onerror = () => {
      recorder.onstop = null;
      finishRecording();
      status('opinion-status', 'Micro bị ngắt. Hãy thử thu lại.', 'error');
    };
    recorder.onstop = async () => {
      formBusy(true);
      mic.getTracks().forEach(track => track.stop());
      try { await prepareAudio(new Blob(chunks, { type: chunks[0]?.type })); }
      catch (error) { status('opinion-status', error.message, 'error'); }
      finally { finishRecording(); }
    };
    recorder.start();
    get('record').textContent = 'Dừng ghi âm';
    formBusy(true);
    status('opinion-status', 'Đang thu giọng thay thế…');
    timer = setTimeout(() => { if (recorder?.state === 'recording') recorder.stop(); }, 30000);
  } catch (error) {
    finishRecording();
    status('opinion-status', error.message, 'error');
  }
};

function base64(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = () => reject(Error('Không đọc được bản thu thay thế.'));
    reader.readAsDataURL(blob);
  });
}

get('opinion').onsubmit = async event => {
  event.preventDefault();
  if (busy || !active) return;
  const decision = editing || 'accepted';
  const existingText = own?.text ?? detail.text;
  const text = decision === 'corrected' ? get('text').value.trim() : existingText;
  if (decision !== 'needs_work' && !text) {
    status('opinion-status', 'Hãy nhập chữ Mông nghe được trước khi xác nhận.', 'error');
    showEditor('corrected');
    get('text').focus();
    return;
  }
  if (decision === 'corrected' && text === existingText && !draft && keepReplacement === Boolean(own?.replacement)) {
    status('opinion-status', 'Hãy sửa chữ hoặc thay bản thu trước khi lưu bản sửa.', 'error');
    return;
  }
  formBusy(true);
  status('opinion-status', 'Đang lưu ý kiến…');
  try {
    await request(route(active), { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
      text, decision, note: get('note').value, sourceSha256: detail.sourceSha256,
      revision: own?.revision ?? null, keepReplacement, ...(draft && { replacement: await base64(draft) }),
    }) });
    active.reviewed = true;
    if (!own) active.opinions++;
    if (decision === 'corrected') get('only-pending').checked = false;
    const selected = renderQueue(rowKey(active));
    await openClip(selected);
    const saved = decision === 'corrected' ? 'Đã lưu bản sửa. Bạn có thể nghe lại rồi xác nhận đạt.' : '✓ Đã lưu ý kiến của bạn.';
    status('status', saved + (selected ? '' : ' Bạn đã xem hết các bản thu.'), 'saved');
  } catch (error) { status('opinion-status', error.message, 'error'); }
  finally { formBusy(false); }
};

try {
  const saved = JSON.parse(sessionStorage.getItem(sessionKey) || 'null');
  if (saved?.name && saved?.key) {
    get('name').value = saved.name;
    void signIn(saved);
  }
} catch { sessionStorage.removeItem(sessionKey); }
