const get = id => document.getElementById(id);
const fragment = location.hash.slice(1);
const tokenPattern = /^[A-Za-z0-9_-]{32}$/u;
const storageKey = 'monglink-recorder-participant';
const listKey = 'monglink-recorder-accounts';
const invitationKey = 'monglink-recorder-group';
const groupInput = new URLSearchParams(fragment).get('join');
if (tokenPattern.test(groupInput || '')) localStorage.setItem(invitationKey, groupInput);
const invite = localStorage.getItem(invitationKey) || '';
const directToken = tokenPattern.test(fragment) ? fragment : '';
let token = directToken || localStorage.getItem(storageKey) || sessionStorage.getItem('monglink-recorder-invite') || '';

let session;
let enrollmentKey;
let active;
let spokenText;
let recorder;
let media;
let context;
let pending;
let previewUrl;
let timer;
let busy = false;

async function api(path, options = {}, credential = token) {
  const res = await fetch('/api/' + path, { ...options,
    headers: { ...options.headers, Authorization: 'Bearer ' + credential }, signal: AbortSignal.timeout(25000) });
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(Error(payload.error || 'Chưa kết nối được máy lưu. Hãy thử lại.'), { status: res.status });
  return payload;
}

function show(id) {
  for (const screen of ['entry', 'account-panel', 'profile-panel', 'record-panel', 'done-panel']) get(screen).hidden = screen !== id;
  const showPin = (id === 'record-panel' || id === 'done-panel') && session?.recoveryCode;
  get('recovery-info').hidden = !showPin;
  if (showPin) get('recovery-number').textContent = session.recoveryCode;
}

function status(text, state = '') {
  get('record-status').textContent = text;
  get('record-status').className = 'status' + (state ? ' ' + state : '');
}

function updateDialectField() {
  const custom = get('dialect').value === 'other';
  get('dialect-other-field').hidden = !custom;
  get('dialect-other').disabled = !custom;
}

function showProfile() {
  get('profile-form').reset();
  if (session?.profile) {
    get('name').value = session.profile.name;
    get('gender').value = session.profile.gender;
    get('dialect').value = session.profile.dialect || '';
    get('dialect-other').value = session.profile.dialectOther || '';
    get('consent').checked = session.profile.consent;
  }
  updateDialectField();
  get('profile-status').textContent = '';
  get('return-accounts').hidden = !!session && !savedPeople().length;
  show('profile-panel');
}

function savedPeople() {
  try {
    const rows = JSON.parse(localStorage.getItem(listKey) || '[]');
    return rows.filter(row => tokenPattern.test(row?.key || '') && typeof row.name === 'string' && typeof row.code === 'string');
  } catch {
    return [];
  }
}

function remember() {
  if (!session?.profile) return;
  const others = savedPeople().filter(row => row.key !== token && row.code !== session.code);
  localStorage.setItem(listKey, JSON.stringify([{ key: token, code: session.code, name: session.profile.name }, ...others]));
  localStorage.setItem(storageKey, token);
  history.replaceState(null, '', location.pathname);
}

function showAccounts() {
  if (busy || recorder || pending) return;
  const buttons = savedPeople().map(row => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = 'Thu tiếp · ' + row.name + ' · ' + row.code.slice(0, 11);
    button.onclick = () => activate(row.key);
    return button;
  });
  const saved = get('saved-people');
  saved.replaceChildren(...buttons);
  saved.hidden = buttons.length === 0;
  get('account-status').textContent = '';
  show('account-panel');
}

async function activate(key) {
  if (busy) return;
  busy = true;
  try {
    const existing = await api('session', {}, key);
    token = key;
    session = existing;
    enrollmentKey = undefined;
    active = undefined;
    remember();
    showCode();
    if (session.profile) nextPrompt(); else showProfile();
  } catch (error) {
    get('account-status').textContent = error.message;
  } finally {
    busy = false;
  }
}

get('accounts').onclick = () => {
  if (recorder || pending) {
    status('Hãy lưu bản thu đang mở trước khi đổi người.');
    return;
  }
  showAccounts();
};
get('return-accounts').onclick = showAccounts;
get('new-person').onclick = () => {
  if (busy) return;
  session = undefined;
  token = '';
  enrollmentKey = undefined;
  active = undefined;
  get('speaker-code').hidden = true;
  showProfile();
};
get('resume-form').addEventListener('submit', async event => {
  event.preventDefault();
  if (busy) return;
  const button = get('resume-person');
  busy = true;
  button.disabled = true;
  get('account-status').textContent = 'Đang đăng nhập…';
  let result;
  try {
    result = await api('recover', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: get('resume-name').value, pin: get('resume-pin').value})}, '');
  } catch (error) {
    get('account-status').textContent = error.message;
  } finally {
    busy = false;
    button.disabled = false;
  }
  get('resume-pin').value = '';
  if (result) await activate(result.key);
});

function showCode() {
  get('speaker-code').textContent = session.code.slice(0, 11);
  get('speaker-code').title = session.code;
  get('speaker-code').hidden = false;
  get('accounts').hidden = false;
}

function nextPrompt() {
  const count = session.prompts.filter(row => row.done).length;
  get('progress').max = session.prompts.length;
  get('progress').value = count;
  get('progress-label').textContent = 'Đã thu ' + count + '/' + session.prompts.length + ' câu';
  const remaining = session.prompts.filter(row => !row.done);
  const priority = count % 3 !== 2;
  const next = remaining.find(row => (row.priority === 'service') === priority) || remaining[0];
  if (!next) {
    get('done-message').textContent = 'Đã lưu ' + count + ' bản thu. Cảm ơn bạn!';
    show('done-panel');
    return;
  }
  window.speechSynthesis?.cancel();
  if (active?.id !== next.id) spokenText = next.mvn;
  active = next;
  updateMongReference();
  get('topic').textContent = (active.batch > 1 ? 'Đợt ' + active.batch + ' · ' : '') + active.topic;
  get('mong-text').textContent = spokenText || '';
  get('vi-text').textContent = active.vi;
  show('record-panel');
  status(count > 0 && count % 40 === 0
    ? 'Bạn có thể nghỉ rồi mở lại trên cùng trình duyệt để thu tiếp.'
    : readsMong() ? 'Bấm Ghi âm và đọc câu tiếng Mông.' : 'Bấm Ghi âm rồi nói ý trên bằng tiếng Mông.');
}

get('check-new').onclick = async () => {
  const button = get('check-new');
  button.disabled = true;
  get('update-status').textContent = 'Đang kiểm tra…';
  try {
    session = await api('session');
    nextPrompt();
    get('update-status').textContent = 'Bạn đã thu hết các câu hiện có.';
    refreshOutreach();
  } catch (error) {
    get('update-status').textContent = error.message;
  } finally {
    button.disabled = false;
  }
};

async function refreshOutreach() {
  try {
    const rows = await api('outreach');
    get('outreach-list').replaceChildren(...rows.map(row => {
      const details = document.createElement('details');
      const title = document.createElement('summary');
      title.textContent = row.title;
      const audio = document.createElement('audio');
      audio.src = row.audioUrl;
      audio.controls = true;
      audio.preload = 'none';
      audio.setAttribute('aria-label', 'Nghe ' + row.title);
      const mong = document.createElement('p');
      mong.textContent = row.mvn;
      const vietnamese = document.createElement('p');
      vietnamese.textContent = row.vi;
      details.append(title, mong, audio, vietnamese);
      return details;
    }));
    get('outreach-library').hidden = rows.length === 0;
  } catch (error) {
    console.warn('Could not update the outreach library.', error);
  }
}

function newToken() {
  const bytes = crypto.getRandomValues(new Uint8Array(24));
  return btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_');
}

get('dialect').onchange = () => {
  updateDialectField();
  if (get('dialect').value === 'other') get('dialect-other').focus();
};

get('profile-form').addEventListener('submit', async event => {
  event.preventDefault();
  get('profile-submit').disabled = true;
  const details = {name: get('name').value, gender: get('gender').value, dialect: get('dialect').value,
    dialectOther: get('dialect-other').disabled ? '' : get('dialect-other').value,
    consent: get('consent').checked};
  const options = {method: 'POST', headers: {'Content-Type': 'application/json'}};
  try {
    if (!session) {
      enrollmentKey ||= tokenPattern.test(token) ? token : newToken();
      localStorage.setItem(storageKey, enrollmentKey);
      token = enrollmentKey;
      await api('enroll', {...options, body: JSON.stringify({...details, key: enrollmentKey})}, invite);
      session = await api('session');
      showCode();
      get('recovery-details').open = true;
    } else {
      const result = await api('profile', {...options, body: JSON.stringify(details)});
      session.profile = result.profile;
      session.recoveryCode = result.recoveryCode;
    }
    remember();
    nextPrompt();
  } catch (error) {
    get('profile-status').textContent = error.message;
  } finally {
    get('profile-submit').disabled = false;
  }
});
get('edit-profile').onclick = showProfile;

function editor(open) {
  get('text-editor').hidden = !open;
  get('edit-text').hidden = open;
  get('record').disabled = open;
  get('edit-profile').disabled = open;
  if (open) {
    get('mong-edit').value = spokenText;
    get('mong-edit').focus();
  } else {
    get('edit-text').focus();
  }
}
function readsMong() {
  return !!active && !active.mvnNeedsReview && get('read-mong').checked;
}

function updateMongReference() {
  get('mong-choice').hidden = !!active?.mvnNeedsReview;
  get('mong-reference').hidden = !readsMong();
}

get('read-mong').onchange = () => {
  updateMongReference();
  if (!readsMong() && !get('text-editor').hidden) {
    editor(false);
    get('read-mong').focus();
  }
};
get('listen-vi').onclick = () => {
  if (busy || recorder || pending || !active) return;
  const speech = window.speechSynthesis;
  if (!speech || typeof SpeechSynthesisUtterance !== 'function') {
    status('Thiết bị chưa đọc được câu tiếng Việt. Bạn có thể nhờ người bên cạnh đọc giúp.', 'error');
    return;
  }
  speech.cancel();
  const utterance = new SpeechSynthesisUtterance(active.vi);
  utterance.lang = 'vi-VN';
  utterance.rate = 0.9;
  const voices = speech.getVoices();
  const voice = voices.find(item => /^vi(?:-|$)/iu.test(item.lang));
  if (voices.length && !voice) {
    status('Thiết bị chưa có giọng đọc tiếng Việt. Bạn có thể nhờ người bên cạnh đọc giúp.', 'error');
    return;
  }
  if (voice) utterance.voice = voice;
  utterance.onerror = ({error}) => {
    if (error !== 'canceled' && error !== 'interrupted') {
      status('Thiết bị chưa đọc được câu tiếng Việt. Bạn có thể nhờ người bên cạnh đọc giúp.', 'error');
    }
  };
  speech.speak(utterance);
};
get('edit-text').onclick = () => editor(true);
get('cancel-text').onclick = () => editor(false);
get('apply-text').onclick = () => {
  const edited = get('mong-edit').value.trim().normalize('NFC').replace(/\s+/gu, ' ');
  if (!edited || /[\p{Cc}\p{Cf}]/u.test(edited)) {
    status('Hãy nhập câu tiếng Mông bạn sẽ đọc.', 'error');
    return;
  }
  spokenText = edited;
  get('mong-text').textContent = spokenText;
  editor(false);
  status('Bấm Ghi âm và đọc câu Mông bạn vừa sửa.');
};

function encodeWav(samples) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  const label = (offset, name) => { for (let i = 0; i < name.length; i++) view.setUint8(offset + i, name.charCodeAt(i)); };
  label(0, 'RIFF'); view.setUint32(4, buffer.byteLength - 8, true); label(8, 'WAVE');
  label(12, 'fmt '); view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, 16000, true); view.setUint32(28, 32000, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
  label(36, 'data'); view.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(44 + i * 2, s < 0 ? s * 32768 : s * 32767, true);
  }
  return new Blob([buffer], { type: 'audio/wav' });
}
async function asWav(blob) {
  const decoded = await context.decodeAudioData(await blob.arrayBuffer());
  const Offline = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const offline = new Offline(1, Math.ceil(decoded.duration * 16000), 16000);
  const source = offline.createBufferSource();
  source.buffer = decoded;
  source.connect(offline.destination);
  source.start();
  return encodeWav((await offline.startRendering()).getChannelData(0));
}

function resetDraft() {
  pending = null;
  if (previewUrl) {
    get('preview').pause();
    get('preview').removeAttribute('src');
    URL.revokeObjectURL(previewUrl);
    previewUrl = undefined;
  }
  get('review-audio').hidden = true;
  get('record').hidden = false;
  get('edit-profile').disabled = false;
  get('edit-text').disabled = false;
  get('read-mong').disabled = false;
  get('listen-vi').disabled = false;
  get('record-label').textContent = 'Ghi âm';
  get('save').textContent = 'Lưu và sang câu tiếp';
}
get('reset').onclick = () => {
  resetDraft();
  status('Bấm Ghi âm để thu lại câu này.');
  get('record').focus();
};

async function upload() {
  if (busy || !pending) return;
  busy = true;
  get('save').disabled = true;
  get('reset').disabled = true;
  status('Đang lưu bản thu…');
  try {
    const result = await api('voice/' + active.id, {method: 'PUT', headers: {
      'Content-Type': 'audio/wav',
      ...(readsMong() ? { 'X-Mong-Text': encodeURIComponent(spokenText) } : { 'X-Mong-Speech-Mode': 'free' }),
    }, body: pending});
    if (result.saved !== active.id) throw Error('Chưa xác nhận được bản thu.');
    active.done = true;
    status('✓ Đã lưu', 'saved');
    await new Promise(resolve => setTimeout(resolve, 650));
    resetDraft();
    nextPrompt();
  } catch (error) {
    if (error.status === 409) {
      try {
        session = await api('session');
        if (session.prompts.some(row => row.id === active.id && row.done)) {
          resetDraft();
          nextPrompt();
          return;
        }
      } catch { /* Keep the local draft if reloading fails. */ }
    }
    if ([400, 413, 415, 422].includes(error.status)) resetDraft();
    else get('save').textContent = 'Gửi lại bản thu';
    status(['TimeoutError', 'TypeError'].includes(error.name) ? 'Chưa lưu được. Kiểm tra mạng rồi bấm Gửi lại bản thu.' : error.message, 'error');
  } finally {
    busy = false;
    get('save').disabled = false;
    get('reset').disabled = false;
    get('record').disabled = false;
  }
}
get('save').onclick = upload;

function stopMicrophone() {
  clearTimeout(timer);
  media?.getTracks().forEach(track => track.stop());
  media = null;
  recorder = null;
  get('record').classList.remove('is-recording');
}

async function startRecording() {
  busy = true;
  get('record').disabled = true;
  get('edit-profile').disabled = true;
  get('edit-text').disabled = true;
  get('read-mong').disabled = true;
  get('listen-vi').disabled = true;
  window.speechSynthesis?.cancel();
  try {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder || !Audio) {
      throw Error('Hãy mở link trong Chrome hoặc Safari để cấp quyền micro.');
    }
    context ||= new Audio();
    await context.resume();
    media = await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, echoCancellation: true, noiseSuppression: true}});
    const chunks = [];
    recorder = new MediaRecorder(media);
    recorder.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    recorder.onerror = () => {
      if (recorder) recorder.onstop = null;
      stopMicrophone();
      resetDraft();
      busy = false;
      get('record').disabled = false;
      status('Micro bị ngắt. Bấm Ghi âm để thử lại.', 'error');
    };
    recorder.onstop = async () => {
      busy = true;
      get('record').disabled = true;
      stopMicrophone();
      try {
        pending = await asWav(new Blob(chunks, {type: chunks[0]?.type}));
        previewUrl = URL.createObjectURL(pending);
        get('preview').src = previewUrl;
        get('record').hidden = true;
        get('review-audio').hidden = false;
        status('Nghe lại. Nếu vừa ý, bấm Lưu và sang câu tiếp.');
      } catch {
        resetDraft();
        status('Không đọc được bản thu. Bấm Ghi âm để thử lại.', 'error');
      } finally {
        busy = false;
        get('record').disabled = false;
      }
    };
    recorder.start();
    timer = setTimeout(() => { if (recorder?.state === 'recording') recorder.stop(); }, 30000);
    get('record-label').textContent = 'Dừng';
    get('record').classList.add('is-recording');
    status('Đang ghi âm. Nói xong bấm Dừng.');
  } catch (error) {
    stopMicrophone();
    resetDraft();
    status(error.name === 'NotAllowedError' ? 'Hãy cho phép trang dùng micro và thử lại.' : error.message, 'error');
  } finally {
    busy = false;
    get('record').disabled = false;
  }
}

get('record').onclick = () => {
  if (busy) return;
  if (recorder?.state === 'recording') {
    busy = true;
    get('record').disabled = true;
    recorder.stop();
  } else if (!pending && !recorder) startRecording();
};

try {
  if (tokenPattern.test(token)) {
    try { session = await api('session'); }
    catch (error) {
      if (error.status !== 401) throw error;
    }
  }
  if (session) {
    remember();
    showCode();
    if (session.profile && directToken) nextPrompt();
    else if (session.profile) showAccounts();
    else showProfile();
  } else {
    showAccounts();
  }
  refreshOutreach();
} catch (error) {
  showAccounts();
  get('account-status').textContent = error.message;
}
