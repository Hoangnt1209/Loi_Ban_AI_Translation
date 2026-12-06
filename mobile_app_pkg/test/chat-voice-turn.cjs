const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const test = require('node:test');
const { createContext, SourceTextModule, SyntheticModule } = require('node:vm');

async function loadChat({ notifyWaiting = false, translateStream, capturedAudio = 'wav' } = {}) {
  const state = { direction: 'vi_to_hmong', recordingState: 'idle', messages: [] };
  const calls = [];
  const endpoints = [];
  const interruptions = [];
  let completeAsr;
  const asrResult = new Promise(resolve => { completeAsr = resolve; });
  const context = createContext({ window: { AndroidLlama: {} }, requestAnimationFrame() {} });
  const module = new SourceTextModule(readFileSync(join(__dirname, '../js/components/ChatTab.js'), 'utf8'), { context });
  const dependencies = {
    '../strings.js': ['STRINGS', {}],
    '../state.js': ['store', {
      getState: () => state,
      setState: update => Object.assign(state, update),
      addMessage: message => state.messages.push(message),
      replaceMessage: (id, message) => {
        const index = state.messages.findIndex(row => row.id === id);
        if (index === -1) return false;
        state.messages[index] = { ...message, id };
        return true;
      },
    }],
    '../services/translatorService.js': ['translatorService', {
      stopSpeaking() { calls.push(['stop speaking']); },
      translateStream,
      speak(text, lang) { calls.push(['speak', text, lang]); },
      transcribe(audio, direction, options) {
        calls.push(['recognition', audio, direction]);
        if (notifyWaiting) options.onWaiting();
        return asrResult;
      },
    }],
    '../services/audioRecorder.js': ['audioRecorder', {
      async start(_waveform, endpoint, _ready, interrupted) {
        calls.push(['capture']);
        endpoints.push(endpoint);
        interruptions.push(interrupted);
        return true;
      },
      async stop({ filterForMong }) { calls.push(['stop', filterForMong]); return capturedAudio; },
      async cancel() { calls.push(['cancel']); },
    }],
    '../services/broadcastService.js': ['broadcastService', { getState: () => ({ isPlaying: false }) }],
    '../services/webSpeechService.js': ['webSpeechService', {}],
    './WaveformCanvas.js': ['WaveformCanvas', class {}],
    './Chips.js': ['QuickPhraseChips', class {}],
  };
  await module.link(path => {
    const [name, value] = dependencies[path];
    return new SyntheticModule([name], function () { this.setExport(name, value); }, { context });
  });
  await module.evaluate();
  const chat = Object.create(module.namespace.ChatTab.prototype);
  Object.assign(chat, {
    container: { querySelector: () => null },
    setDockMode() {},
    removeStreamingBubble() {},
    createStreamingBubble() {},
    handleRecognizedVoice(...args) {
      calls.push(['translation', ...args]);
      state.recordingState = 'idle';
    },
  });
  return { chat, state, calls, endpoints, interruptions, completeAsr };
}

test('changing direction during recording or recognition applies to the following turn', async () => {
  for (const switchBeforeStop of [true, false]) {
    const { chat, state, calls, completeAsr } = await loadChat();
    state.direction = 'hmong_to_vi';
    await chat.startRecordingProcess();
    if (switchBeforeStop) state.direction = 'vi_to_hmong';
    const pending = chat.stopRecordingProcess();
    state.direction = 'vi_to_hmong';
    await chat.startRecordingProcess();
    const errorMessage = switchBeforeStop ? 'Hãy kiểm tra địa điểm trong câu đã nghe.' : undefined;
    completeAsr({ text: 'Côx muk qơư tưs?', needsReview: true, errorMessage });
    await pending;
    assert.deepEqual(calls, [
      ['stop speaking'],
      ['capture'],
      ['stop', true],
      ['recognition', 'wav', 'hmong_to_vi'],
      ['translation', 'Côx muk qơư tưs?', true, undefined, undefined, 'hmong_to_vi', errorMessage, undefined, undefined],
    ]);
    await chat.startRecordingProcess();
    assert.equal(chat.recordingTurn.direction, 'vi_to_hmong');
  }
});

test('a Vietnamese alternative reaches the voice review even without a Mông transcript', async () => {
  const { chat, state, calls, completeAsr } = await loadChat();
  state.direction = 'hmong_to_vi';
  await chat.startRecordingProcess();
  const pending = chat.stopRecordingProcess();
  completeAsr({ text: '', needsReview: true, vietnameseAlternative: 'TÔI MUỐN MUA MƯỜI HAI CON LỢN' });
  await pending;
  assert.deepEqual(calls.at(-1), ['translation', '', true, undefined, undefined, 'hmong_to_vi',
    undefined, 'TÔI MUỐN MUA MƯỜI HAI CON LỢN', undefined]);
  assert.equal(state.direction, 'hmong_to_vi');
});

test('voice review retains the confirmed warning when a month range needs checking', async () => {
  const { chat, state, completeAsr } = await loadChat();
  delete chat.handleRecognizedVoice;
  state.direction = 'hmong_to_vi';
  await chat.startRecordingProcess();
  const pending = chat.stopRecordingProcess();
  const text = 'lai châu thâuv tưs cux zôngx ziv muôx cuz tox cuz jôngr siêz hâur cheix ntux kruôr txix li plâuz niêx shông';
  const details = ['Lai Châu có nguy cơ cháy rừng cao trong mùa khô.'];
  completeAsr({ text, needsReview: true, errorMessage: 'Chưa nghe rõ khoảng tháng.', verifiedDetails: details });
  await pending;
  assert.equal(state.messages.length, 1);
  assert.equal(state.messages[0].original, text);
  assert.equal(state.messages[0].source, 'incomplete_voice_statement');
  assert.equal(state.messages[0].translation, '');
  assert.equal(state.messages[0].errorMessage, 'Chưa nghe rõ khoảng tháng.');
  assert.deepEqual(state.messages[0].verifiedDetails, details);
});

test('voice revisions keep their direction and update the original turn after success', async () => {
  const { chat, state, calls } = await loadChat({
    translateStream: async (text, direction, { onComplete }) => {
      assert.equal(text, 'Pêz cur thiêz!');
      assert.equal(direction, 'hmong_to_vi');
      onComplete({ original: text, translation: 'Giúp tôi với!', isHmongTranslation: false });
    },
  });
  state.messages = [{ id: 'voice', isError: true, original: 'cur thiêz' }];
  await chat.processTextInput('Pêz cur thiêz!', 'hmong_to_vi', { id: 'voice', onError: assert.fail });
  assert.equal(state.messages.length, 1);
  assert.equal(state.messages[0].id, 'voice');
  assert.equal(state.messages[0].translation, 'Giúp tôi với!');
  assert.equal(state.messages[0].voiceDirection, 'hmong_to_vi');
  assert.deepEqual(calls, [['speak', 'Giúp tôi với!', 'vi-VN']]);
});

test('a failed voice revision keeps the prior turn and lets the editor show the error', async () => {
  const prior = { id: 'voice', original: 'cur thiêz', isError: true };
  const { chat, state, calls } = await loadChat({
    translateStream: async (_text, _direction, { onError }) => onError({ errorMessage: 'Dịch chưa xong.' }),
  });
  state.messages = [prior];
  let message;
  await chat.processTextInput('Pêz cur thiêz!', 'hmong_to_vi', { id: 'voice', onError: result => { message = result; } });
  assert.equal(message, 'Dịch chưa xong.');
  assert.equal(state.messages.length, 1);
  assert.equal(state.messages[0], prior);
  assert.equal(state.recordingState, 'idle');
  assert.deepEqual(calls, []);
});

test('a cancelled recording cannot stop the next turn with a late endpoint', async () => {
  const { chat, state, calls, endpoints } = await loadChat();
  await chat.startRecordingProcess();
  await chat.cancelRecordingProcess();
  state.direction = 'hmong_to_vi';
  await chat.startRecordingProcess();
  endpoints[0]();
  assert.equal(state.recordingState, 'recording');
  assert.equal(chat.recordingTurn.direction, 'hmong_to_vi');
  assert.deepEqual(calls, [['stop speaking'], ['capture'], ['cancel'], ['stop speaking'], ['capture']]);
});

test('the recording screen shows recognizer loading and reports startup failure distinctly', async () => {
  const { chat, state, calls, completeAsr } = await loadChat({ notifyWaiting: true });
  state.direction = 'hmong_to_vi';
  const label = {};
  chat.container.querySelector = selector => selector === '#mic-status-label' ? label : null;
  chat.showUnrecognizedVoice = (...args) => calls.push(['error', ...args]);
  await chat.startRecordingProcess();
  const pending = chat.stopRecordingProcess();
  await new Promise(resolve => setImmediate(resolve));
  assert.match(label.textContent, /đang nạp bộ nhận dạng/iu);
  completeAsr({ text: '', errorMessage: 'Bộ nhận dạng giọng nói chưa khởi động được.' });
  await pending;
  assert.deepEqual(calls.at(-1), [
    'error', 'hmong_to_vi', 'Bộ nhận dạng giọng nói chưa khởi động được.',
  ]);
});

test('a lost microphone cancels the incomplete turn and cannot cancel a subsequent turn', async () => {
  const { chat, state, calls, interruptions } = await loadChat();
  state.direction = 'hmong_to_vi';
  await chat.startRecordingProcess();
  state.direction = 'vi_to_hmong';
  await interruptions[0]();
  assert.equal(state.recordingState, 'idle');
  assert.equal(state.messages[0].voiceDirection, 'hmong_to_vi');
  assert.match(state.messages[0].errorMessage, /micro bị ngắt/iu);
  assert.deepEqual(calls, [['stop speaking'], ['capture'], ['cancel']]);
  await chat.startRecordingProcess();
  await interruptions[0]();
  assert.equal(state.recordingState, 'recording');
  assert.equal(state.messages.length, 1);
});

test('insufficient audio is explained without invoking the recognizer', async () => {
  const { chat, state, calls } = await loadChat({ capturedAudio: null });
  await chat.startRecordingProcess();
  await chat.stopRecordingProcess();
  assert.equal(state.recordingState, 'idle');
  assert.match(state.messages[0].errorMessage, /chưa thu đủ âm thanh/iu);
  assert.deepEqual(calls, [['stop speaking'], ['capture'], ['stop', false]]);
});

test('Store persistent context window filters noise, enforces session reset across reload, and expires after 15m idle', async () => {
  const storage = new Map();
  const makeStore = async (modelPath) => {
    const ctx = createContext({
      localStorage: {
        getItem: k => (storage.has(k) ? storage.get(k) : null),
        setItem: (k, v) => storage.set(k, String(v)),
        removeItem: k => storage.delete(k),
      },
      window: { AndroidLlama: { getModelPath: () => modelPath } },
      console: { warn() {} },
    });
    const mod = new SourceTextModule(readFileSync(join(__dirname, '../js/state.js'), 'utf8'), { context: ctx });
    const deps = {
      './services/settingsService.js': ['settingsService', { getSettings: () => ({}) }],
      './services/broadcastService.js': ['broadcastService', { getState: () => ({}), subscribe() {} }],
    };
    await mod.link(p => new SyntheticModule([deps[p][0]], function () { this.setExport(deps[p][0], deps[p][1]); }, { context: ctx }));
    await mod.evaluate();
    return mod.namespace.store;
  };

  // ASSUMPTION-001: single-turn V22 defaults contextEnabled=false; V23 defaults true
  const sV22 = await makeStore('/data/models/hmong-hy-mt1.5-1.8b-v22-apex-imatrix-q4_k_m.gguf');
  assert.equal(sV22.getState().contextMeta.contextEnabled, false);
  storage.clear();

  const s = await makeStore('/data/models/hmong-hy-mt3-1.8b-v23-blackwell-imatrix-q4_k_m.gguf');
  assert.equal(s.getState().contextMeta.contextEnabled, true);
  // msg_init (source='corpus') must never leak into active context
  assert.equal(s.getActiveContextWindow(4, 250).length, 0);

  s.addMessage({ role: 'officer', original: 'Bác mất mấy con trâu?', translation: 'Côx plox pêz tsơưx tuk tur?', isHmongTranslation: true, source: 'native_on_device_ai' });
  s.addMessage({ role: 'villager', original: 'lỗi', translation: '', isError: true, source: 'ai_offline' });
  s.addMessage({ role: 'villager', original: 'Plox oz tuk.', translation: 'Mất hai con trâu.', isHmongTranslation: false, source: 'native_on_device_ai' });

  const win = s.getActiveContextWindow(4, 250);
  assert.equal(win.length, 2);
  assert.equal(win[0].role, 'officer');
  assert.equal(win[1].role, 'citizen');

  // Revision before turn 2 sees ONLY turn 1 (excludes itself and later turns)
  const turn2Id = s.getState().messages.at(-1).id;
  const revWin = s.getActiveContextWindow(4, 250, 15 * 60 * 1000, turn2Id);
  assert.equal(revWin.length, 1);
  assert.equal(revWin[0].src, 'Bác mất mấy con trâu?');

  // 15-minute idle expiration clears active context automatically
  const futureNow = Date.now() + 16 * 60 * 1000;
  assert.equal(s.getActiveContextWindow(4, 250, 15 * 60 * 1000, null, futureNow).length, 0);

  // startNewContextSession resets window to 0 and persists across reload
  s.startNewContextSession();
  assert.equal(s.getActiveContextWindow(4, 250).length, 0);
  const reloaded = await makeStore('/data/models/hmong-hy-mt3-1.8b-v23-blackwell-imatrix-q4_k_m.gguf');
  assert.equal(reloaded.getActiveContextWindow(4, 250).length, 0);
  assert.ok(reloaded.getState().messages.some(m => m.type === 'session_divider'));
});
