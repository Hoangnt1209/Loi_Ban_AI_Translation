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
let recordingRequest;
let recordingUrl;
let auditAudioRequest;
let auditAudioUrl;
const auditDecisions = { accepted: 'Đạt', corrected: 'Đã sửa', needs_work: 'Cần xử lý' };


async function request(route, options = {}, audio = false) {
  const res = await fetch('/api/admin/' + route, { ...options,
    headers: { Authorization: 'Bearer ' + credential, ...options.headers } });
  if (res.ok && audio) return {
    blob: await res.blob(),
    freeSpeech: res.headers.get('x-mong-speech-mode') === 'free',
    transcript: decodeURIComponent(res.headers.get('x-mvn-transcript') || ''),
  };
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(Error(payload.error || 'Máy chủ chưa phản hồi.'), { status: res.status });
  return payload;
}

function clearRecording() {
  recordingRequest?.abort();
  const player = get('recording-player');
  player.hidden = true;
  get('recording-panel').append(player);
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
  const panel = get('recording-panel');
  const title = get('recording-title');
  const status = get('recording-status');
  const list = get('recording-list');
  title.textContent = 'Bản thu của ' + user.name;
  list.replaceChildren();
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
    const rows = await request('recordings/' + user.code, { signal: controller.signal });
    if (controller.signal.aborted) return;
    list.replaceChildren(...rows.map(row => {
      const item = document.createElement('li');
      const label = document.createElement('small');
      label.textContent = [row.id, row.topic].filter(Boolean).join(' · ');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'text-button recording-button';
      button.textContent = row.vi ? 'Nghe · ' + row.vi : 'Nghe bản thu ' + row.id;
      button.onclick = () => playRecording(user.code, row, item);
      item.append(label, button);
      return item;
    }));
    status.textContent = rows.length ? rows.length + ' bản thu' : 'Người này chưa có bản thu.';
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = error.message;
  }
}

async function playRecording(code, row, item) {
  clearRecording();
  const player = get('recording-player');
  const status = get('recording-clip-status');
  const transcript = get('recording-transcript');
  const audio = get('recording-audio');
  item.append(player);
  player.hidden = false;
  transcript.hidden = true;
  status.textContent = 'Đang tải bản thu…';
  const controller = recordingRequest = new AbortController();
  try {
    const clip = await request('recordings/' + code + '/' + row.id, { signal: controller.signal }, true);
    if (controller.signal.aborted) return;
    if (clip.freeSpeech) transcript.textContent = 'Người thu nói theo cách của mình. Cần nghe và chép lời.';
    else if (!clip.transcript) transcript.textContent = 'Bản thu này chưa có chữ Mông lưu kèm.';
    else {
      const fromPrompt = clip.transcript.normalize('NFC') === row.mvn?.normalize('NFC');
      const label = fromPrompt && row.mvnNeedsReview ? 'Bản nháp kịch bản pha tiếng Việt'
        : fromPrompt ? 'Câu Mông gợi ý từ kịch bản' : 'Chữ Mông lưu kèm';
      transcript.textContent = label + ' · ' + clip.transcript + ' (chưa đối chiếu bản thu)';
    }
    transcript.hidden = false;
    recordingUrl = URL.createObjectURL(clip.blob);
    audio.src = recordingUrl;
    audio.hidden = false;
    status.textContent = '';
    await audio.play().catch(() => {});
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = error.message;
  }
}

function clearAuditAudio() {
  auditAudioRequest?.abort();
  const panel = get('audit-player');
  const player = get('audit-audio');
  player.pause();
  player.removeAttribute('src');
  player.load();
  player.hidden = panel.hidden = true;
  get('audit-reviewer').append(panel);
  if (auditAudioUrl) URL.revokeObjectURL(auditAudioUrl);
  auditAudioUrl = undefined;
}

async function playAudit(row, replacement, item) {
  clearAuditAudio();
  const panel = get('audit-player');
  const status = get('audit-player-status');
  const player = get('audit-audio');
  item.append(panel);
  panel.hidden = false;
  status.textContent = 'Đang tải bản thu…';
  const controller = auditAudioRequest = new AbortController();
  const clip = row.code + '/' + row.id;
  try {
    const path = replacement ? 'audit-audio/' + clip + '/' + row.reviewerId : 'recordings/' + clip;
    const { blob } = await request(path, { signal: controller.signal }, true);
    if (controller.signal.aborted) return;
    auditAudioUrl = URL.createObjectURL(blob);
    player.src = auditAudioUrl;
    player.hidden = false;
    status.textContent = replacement ? 'Bản thu thay thế' : 'Bản thu gốc';
    await player.play().catch(() => {});
  } catch (error) { if (!controller.signal.aborted) status.textContent = error.message; }
}

function showAuditor(reviewerRows, opener) {
  clearAuditAudio();
  for (const button of get('audit-reviewers').querySelectorAll('button')) {
    button.setAttribute('aria-pressed', String(button === opener));
  }
  const heading = get('audit-reviewer-title');
  heading.textContent = reviewerRows[0].reviewer;
  get('audit-results').replaceChildren(...reviewerRows.map(row => {
    const item = document.createElement('li');
    const prompt = document.createElement('strong');
    prompt.textContent = row.vi || row.id;
    const metadata = document.createElement('p');
    metadata.textContent = [auditDecisions[row.decision], row.topic, row.code, row.id].filter(Boolean).join(' · ');
    item.append(prompt, metadata);
    for (const [label, value] of [['Chữ Mông', row.text], ['Ghi chú', row.note]]) {
      if (!value) continue;
      const p = document.createElement('p');
      p.textContent = label + ' · ' + value;
      item.append(p);
    }
    for (const replacement of row.replacement ? [false, true] : [false]) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'text-button';
      button.textContent = replacement ? 'Nghe bản thay thế' : 'Nghe bản gốc';
      button.onclick = () => playAudit(row, replacement, item);
      item.append(button);
    }
    return item;
  }));
  get('audit-reviewer').hidden = false;
  heading.focus();
}

async function refreshAudits() {
  const status = get('audit-status');
  const reload = get('audit-reload');
  if (!credential || reload.disabled) return;
  reload.disabled = true;
  status.textContent = 'Đang tải kết quả duyệt…';
  clearAuditAudio();
  get('audit-reviewer').hidden = true;
  get('audit-reviewers').replaceChildren();
  try {
    const rows = await request('audits');
    const grouped = new Map();
    for (const row of rows) {
      if (!grouped.has(row.reviewerId)) grouped.set(row.reviewerId, []);
      grouped.get(row.reviewerId).push(row);
    }
    const reviewers = [...grouped.values()].sort((a, b) => a[0].reviewer.localeCompare(b[0].reviewer, 'vi'));
    status.textContent = reviewers.length ? `${reviewers.length} người đã gửi · ${rows.length} ý kiến` : 'Chưa có ý kiến duyệt.';
    get('audit-reviewers').replaceChildren(...reviewers.map(reviews => {
      const li = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'text-button';
      button.textContent = reviews[0].reviewer;
      button.setAttribute('aria-pressed', 'false');
      button.onclick = () => showAuditor(reviews, button);
      const counts = Object.entries(auditDecisions).map(([decision, label]) =>
        reviews.filter(row => row.decision === decision).length + ' ' + label.toLowerCase());
      li.append(button, document.createTextNode(' · ' + counts.join(' · ')));
      return li;
    }));
  } catch (error) { status.textContent = error.message; }
  finally { reload.disabled = false; }
}

get('audit-details').ontoggle = event => {
  if (event.currentTarget.open) void refreshAudits();
  else {
    clearAuditAudio();
    get('auditor-key-output').hidden = true;
    get('auditor-key-output').textContent = '';
  }
};
get('audit-reload').onclick = refreshAudits;
get('show-auditor-key').onclick = async () => {
  const button = get('show-auditor-key');
  const output = get('auditor-key-output');
  if (!output.hidden) { output.hidden = true; output.textContent = ''; return; }
  button.disabled = true;
  try {
    const { key } = await request('auditor-key');
    output.textContent = key;
  } catch (error) {
    output.textContent = error.message;
  } finally {
    button.disabled = false;
    output.hidden = false;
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
      const name = document.createElement('button');
      name.type = 'button';
      name.className = 'text-button';
      name.textContent = user.name;
      name.setAttribute('aria-label', 'Xem bản thu của ' + user.name);
      name.onclick = () => showRecordings(user, name);
      li.append(name, document.createTextNode(' · ' + [user.gender, dialect, user.code,
        user.completed + '/' + total + ' câu', last].filter(Boolean).join(' · ')));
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
    get('admin-audits').hidden = false;
    get('batch-panel').hidden = false;
    get('outreach-panel').hidden = false;
  } catch (error) {
    clearRecording();
    clearAuditAudio();
    get('recording-panel').hidden = true;
    if (error.status === 401) {
      credential = '';
      sessionStorage.removeItem(adminStorage);
    }
    get('access-panel').hidden = false;
    get('access-panel').open = true;
    get('admin-progress').hidden = true;
    get('admin-audits').hidden = true;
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
