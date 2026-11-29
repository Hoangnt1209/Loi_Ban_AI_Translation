const get = id => document.getElementById(id);
const adminStorage = 'monglink-admin-key';
const keyPattern = /^[A-Za-z0-9_-]{32}$/u;
const fragment = location.hash.slice(1);
if (keyPattern.test(fragment)) {
  sessionStorage.setItem(adminStorage, fragment);
  history.replaceState(null, '', location.pathname);
}
let credential = sessionStorage.getItem(adminStorage) || '';
let active;
let objectUrl;
let audioLimit = 12 * 1024 * 1024;
let recordingCode;
let recordingRequest;
let recordingUrl;

async function request(route, options = {}, audio = false) {
  const res = await fetch('/api/admin/' + route, { ...options,
    headers: { Authorization: 'Bearer ' + credential, ...options.headers } });
  if (res.ok && audio) return res.blob();
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(Error(payload.error || 'Máy chủ chưa phản hồi.'), { status: res.status });
  return payload;
}

function clearRecording() {
  recordingRequest?.abort();
  const audio = get('recording-audio');
  audio.pause();
  audio.hidden = true;
  if (recordingUrl) {
    audio.removeAttribute('src');
    audio.load();
    URL.revokeObjectURL(recordingUrl);
    recordingUrl = undefined;
  }
}

async function showRecordings(user, opener) {
  clearRecording();
  recordingCode = user.code;
  const panel = get('recording-panel');
  const title = get('recording-title');
  const status = get('recording-status');
  title.textContent = 'Bản thu của ' + user.name;
  get('recording-controls').hidden = true;
  panel.hidden = false;
  get('recording-close').onclick = () => {
    clearRecording();
    panel.hidden = true;
    if (opener.isConnected) opener.focus();
  };
  get('recording-close').focus();
  status.textContent = 'Đang tải danh sách bản thu…';
  const controller = recordingRequest = new AbortController();
  try {
    const rows = await request('recordings/' + recordingCode, { signal: controller.signal });
    if (controller.signal.aborted) return;
    get('recording-clip').replaceChildren(...rows.map(row =>
      new Option([row.id, row.vi].filter(Boolean).join(' · '), row.id)));
    get('recording-play').disabled = false;
    get('recording-controls').hidden = rows.length === 0;
    status.textContent = rows.length ? rows.length + ' bản thu' : 'Người này chưa có bản thu.';
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = error.message;
  }
}

get('recording-clip').onchange = () => {
  clearRecording();
  get('recording-status').textContent = '';
  get('recording-play').disabled = false;
};
get('recording-play').onclick = async () => {
  clearRecording();
  const button = get('recording-play');
  const status = get('recording-status');
  const audio = get('recording-audio');
  const id = get('recording-clip').value;
  button.disabled = true;
  status.textContent = 'Đang tải bản thu…';
  const controller = recordingRequest = new AbortController();
  try {
    const clip = await request('recordings/' + recordingCode + '/' + id, { signal: controller.signal }, true);
    if (controller.signal.aborted) return;
    recordingUrl = URL.createObjectURL(clip);
    audio.src = recordingUrl;
    audio.hidden = false;
    status.textContent = '';
    await audio.play().catch(() => {});
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = error.message;
  } finally {
    if (!controller.signal.aborted) button.disabled = false;
  }
};

function choose(row) {
  if (get('publish-button').disabled) return;
  active = row;
  get('publish').reset();
  get('active-title').textContent = row.title;
  get('outreach-vi').value = row.vi;
  get('outreach-mvn').value = row.mvn || '';
  get('reviewer').value = row.approvedBy || '';
  get('source').hidden = !row.source;
  if (row.source) get('source').href = row.source;
  get('publish-status').textContent = '';
  preview();
  get('publish').hidden = false;
  get('outreach-vi').focus();
}

function preview() {
  const audio = get('admin-preview');
  audio.pause();
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  const file = get('outreach-audio').files[0];
  objectUrl = file ? URL.createObjectURL(file) : null;
  const url = objectUrl || active.audioUrl;
  if (url) audio.src = url;
  else audio.removeAttribute('src');
  audio.hidden = !url;
}
get('outreach-audio').onchange = preview;

async function refreshSummary() {
  const status = get('summary-status');
  try {
    const res = await fetch('/api/progress');
    if (!res.ok) throw Error('Chưa tải được số liệu. Hãy bấm Làm mới.');
    const { participants, recorded, total } = await res.json();
    status.textContent = `${participants} người đăng ký · ${recorded} bản thu · ${total} câu trong kịch bản`;
  } catch {
    status.textContent = 'Chưa tải được số liệu. Hãy bấm Làm mới.';
  }
}

async function refresh() {
  if (!credential) return;
  try {
    const report = await request('progress');
    const { users, total, outreach } = report;
    audioLimit = report.outreachMaxBytes || audioLimit;
    sessionStorage.setItem(adminStorage, credential);
    get('access-form').reset();
    get('access-panel').hidden = true;
    get('admin-status').hidden = true;
    const items = users.map(user => {
      const li = document.createElement('li');
      const last = user.lastRecording ? new Date(user.lastRecording).toLocaleString('vi-VN') : 'Chưa có bản thu';
      const dialect = { 'mong-do': 'Mông Đơ / Mông Trắng', 'mong-lenh': 'Mông Lềnh',
        other: user.dialectOther || '' }[user.dialect];
      li.textContent = [user.name, user.gender, dialect, user.code,
        user.completed + '/' + total + ' câu', last].filter(Boolean).join(' · ');
      if (user.recorded > 0) {
        const listen = document.createElement('button');
        listen.type = 'button';
        listen.className = 'text-button';
        listen.textContent = 'Nghe bản thu';
        listen.setAttribute('aria-label', 'Nghe bản thu của ' + user.name);
        listen.onclick = () => showRecordings(user, listen);
        li.append(listen);
      }
      return li;
    });
    get('users').replaceChildren(...items);
    get('drafts').replaceChildren(...outreach.map(row => {
      const li = document.createElement('li');
      const button = document.createElement('button');
      button.className = 'text-button';
      button.type = 'button';
      button.textContent = row.title;
      button.onclick = () => choose(row);
      li.append(button, document.createTextNode(row.ready ? ' · Đã phát hành' : ' · Chờ bản Mông và bản thu'));
      return li;
    }));
    get('admin-progress').hidden = false;
    get('batch-panel').hidden = false;
    get('outreach-panel').hidden = false;
  } catch (error) {
    clearRecording();
    get('recording-panel').hidden = true;
    if (error.status === 401) {
      credential = '';
      sessionStorage.removeItem(adminStorage);
    }
    get('access-panel').hidden = false;
    get('access-panel').open = true;
    get('admin-progress').hidden = true;
    get('batch-panel').hidden = true;
    get('outreach-panel').hidden = true;
    get('admin-status').hidden = false;
    get('admin-status').textContent = error.message;
  }
}

const refreshPage = () => Promise.all([refreshSummary(), refresh()]);
get('reload').onclick = refreshPage;
get('access-form').addEventListener('submit', async event => {
  event.preventDefault();
  const input = get('access-key');
  const key = input.value.trim();
  if (!keyPattern.test(key)) {
    get('admin-status').hidden = false;
    get('admin-status').textContent = 'Hãy nhập đủ mã quản trị.';
    input.focus();
    return;
  }
  const button = get('access-submit');
  credential = key;
  button.disabled = true;
  try { await refresh(); }
  finally { button.disabled = false; }
});
get('add-batch').addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = get('batch-submit');
  const status = get('batch-status');
  const pairs = [];
  const lines = get('batch-pairs').value.split(/\r?\n/u);
  for (const [index, line] of lines.entries()) {
    if (!line.trim()) continue;
    const parts = line.split('|').map(value => value.trim());
    if (parts.length !== 2 || parts.some(value => !value)) {
      status.textContent = 'Dòng ' + (index + 1) + ' cần có hai câu cách nhau bằng dấu |.';
      return;
    }
    pairs.push({ vi: parts[0], mvn: parts[1] });
  }
  button.disabled = true;
  status.textContent = 'Đang thêm đợt câu…';
  try {
    const result = await request('batches', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic: get('batch-topic').value, pairs, service: get('batch-priority').checked }) });
    status.textContent = 'Đợt ' + result.batch + ' có ' + result.added + ' cặp câu.';
    form.reset();
    await refreshPage();
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
get('publish').addEventListener('submit', async event => {
  event.preventDefault();
  const { id } = active;
  const file = get('outreach-audio').files[0];
  if (!file || file.size > audioLimit) {
    get('publish-status').textContent = 'Chọn bản thu tối đa ' + (audioLimit / 1024 ** 2) + ' MB.';
    return;
  }
  const metadata = { vi: get('outreach-vi').value, mvn: get('outreach-mvn').value,
    approvedBy: get('reviewer').value, confirmed: get('checked').checked };
  get('publish-button').disabled = true;
  get('publish-status').textContent = 'Đang tải bản thu…';
  try {
    const packet = new Blob([JSON.stringify(metadata) + '\n', file], { type: 'application/octet-stream' });
    await request('outreach/' + id, { method: 'PUT', body: packet });
    get('publish-status').textContent = 'Đã phát hành bài và bản thu.';
    await refresh();
  } catch (error) {
    get('publish-status').textContent = error.message;
  } finally {
    get('publish-button').disabled = false;
  }
});

await refreshPage();
