const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const test = require('node:test');
const { createContext, runInNewContext, SourceTextModule, SyntheticModule } = require('node:vm');

async function loadRecorder(globals = {}) {
  const context = createContext(globals);
  const service = new SourceTextModule(readFileSync(join(__dirname, '../js/services/audioRecorder.js'), 'utf8'), { context });
  const settings = new SyntheticModule(['settingsService'], function () {
    this.setExport('settingsService', { getSettings: () => ({}) });
  }, { context });
  await service.link(() => settings);
  await service.evaluate();
  return service.namespace;
}

test('capture resampling preserves speech frequency amplitudes and rejects aliasing', async () => {
  const { resampleForRecognition: resample } = await loadRecorder();
  const signal = (rate, hz) => Float32Array.from({ length: rate / 4 }, (_, i) =>
    Math.sin(2 * Math.PI * hz * i / rate));
  const rms = x => Math.sqrt(x.reduce((total, value) => total + value * value, 0) / x.length);
  for (const rate of [48000, 44100]) {
    const speech = resample(signal(rate, 1000), rate);
    assert.equal(speech.length, 4000);
    assert.ok(Math.abs(rms(speech.slice(64, -64)) - Math.SQRT1_2) < 0.02);
    const highBand = resample(signal(rate, 12000), rate);
    assert.ok(rms(highBand.slice(64, -64)) < 0.01);
  }
  const alreadyMatched = signal(16000, 1000);
  assert.equal(resample(alreadyMatched, 16000), alreadyMatched);
});

test('whole-number resampling keeps filter timing and treats the recording edges as silence', async () => {
  const { resampleForRecognition: resample } = await loadRecorder();
  for (const rate of [32000, 48000, 96000]) {
    const stride = rate / 16000;
    const length = stride * 64 + 1;
    const first = new Float32Array(length);
    const last = new Float32Array(length);
    const center = new Float32Array(length);
    first[0] = 1;
    last[length - 1] = 1;
    center[stride * 32] = 1;
    const beginning = resample(first, rate);
    const ending = resample(last, rate);
    const middle = resample(center, rate);
    assert.equal(beginning.length, Math.round(length / stride));
    assert.equal(beginning[0], middle[32]);
    assert.equal(beginning[1], middle[31]);
    if (beginning.length === 65) assert.equal(ending[64], beginning[0]);
    assert.equal(beginning.at(-1), 0);
    assert.equal(ending[0], 0);
    assert.ok(Array.from(middle).every(Number.isFinite));
  }
});

test('audio worklet sends all samples, including the partial block on stop', () => {
  const messages = [];
  let Capture;
  runInNewContext(readFileSync(join(__dirname, '../js/audio-capture-worklet.js'), 'utf8'), {
    AudioWorkletProcessor: class {
      constructor() {
        this.port = { postMessage: data => messages.push(data) };
      }
    },
    registerProcessor(name, processor) {
      assert.equal(name, 'monglink-capture');
      Capture = processor;
    },
  });
  const worklet = new Capture();
  const source = Float32Array.from({ length: 4103 }, (_, index) => index / 4103);
  worklet.process([[source.slice(0, 3072)]]);
  worklet.process([[source.slice(3072)]]);
  assert.equal(messages[0].length, 4096);
  worklet.port.onmessage();
  assert.deepEqual(Array.from(messages[1]), Array.from(source.slice(4096)));
  assert.equal(messages[2], null);
  worklet.process([[source]]);
  assert.equal(messages.length, 3);
});

async function startMockCapture(onAutoStop, nativeVad, { sampleRate = 16000, onInterrupted } = {}) {
  const node = () => ({ connect() {}, disconnect() {} });
  let port;
  let time = 1;
  const queued = [];
  const track = new EventTarget();
  track.stop = () => {};
  const { AudioRecorder } = await loadRecorder({
    window: {
      AndroidLlama: nativeVad,
      AudioContext: class {
        sampleRate = sampleRate;
        audioWorklet = { addModule: async () => {} };
        createAnalyser() {
          return { ...node(), frequencyBinCount: 1, getByteFrequencyData() {} };
        }
        createMediaStreamSource = node;
        createGain = () => ({ ...node(), gain: {} });
        async close() {}
      },
    },
    Date: { now: () => time },
    document: { baseURI: 'https://localhost/' },
    URL,
    Blob,
    btoa,
    console,
    navigator: { mediaDevices: { getUserMedia: async () => ({ getTracks: () => [track] }) } },
    requestAnimationFrame: () => 1,
    cancelAnimationFrame() {},
    setTimeout,
    clearTimeout,
    AudioWorkletNode: class {
      connect() {}
      disconnect() {}
      constructor() {
        this.port = port = {
          close() {},
          postMessage: () => {
            for (const data of queued) port.onmessage({ data });
            port.onmessage({ data: null });
          },
        };
      }
    },
  });
  const recorder = new AudioRecorder();
  assert.ok(await recorder.start(null, onAutoStop, null, onInterrupted));
  return {
    recorder,
    track,
    frame(level, length = 4096) {
      port.onmessage({ data: new Float32Array(length).fill(level) });
    },
    queue(level, length) {
      queued.push(new Float32Array(length).fill(level));
    },
    advance(milliseconds) { time += milliseconds; },
  };
}

test('auto-stop measures silence in captured audio when frame delivery stalls or arrives in a batch', async () => {
  const nativeStillListening = {
    beginSpeechEndpointDetection: () => true,
    detectSpeechEndpoint: () => 0,
  };
  for (const nativeVad of [undefined, nativeStillListening]) {
    let stops = 0;
    const capture = await startMockCapture(() => { stops++; }, nativeVad);
    capture.frame(0);
    capture.frame(0.12);
    capture.advance(1600);
    for (let i = 0; i < 4; i++) capture.frame(0);
    assert.equal(stops, 0, 'four frames contain only 1.024 seconds of silence');
    capture.frame(0);
    assert.equal(stops, 1, 'five frames contain 1.28 seconds of silence');
    await capture.recorder.stop();
  }
});

test('stopping flushes the queued short reply and its final partial block immediately', async () => {
  const capture = await startMockCapture();
  const stopped = capture.recorder.stop();
  capture.frame(0.10, 2000);
  capture.queue(0.20, 500);
  const wav = new DataView(await (await stopped).arrayBuffer());
  assert.equal(wav.getUint32(40, true), 2500 * 2);
  assert.equal(wav.getInt16(44, true), 3276);
  assert.equal(wav.getInt16(44 + 2499 * 2, true), 6553);
});

test('a microphone interruption is reported once and deliberate recording stops remove the listener', async () => {
  let interruptions = 0;
  const onInterrupted = () => { interruptions++; };
  const active = await startMockCapture(null, undefined, { onInterrupted });
  active.track.dispatchEvent(new Event('ended'));
  active.track.dispatchEvent(new Event('ended'));
  assert.equal(interruptions, 1);
  await active.recorder.cancel();

  const clean = await startMockCapture(null, undefined, { onInterrupted });
  await clean.recorder.stop();
  clean.track.dispatchEvent(new Event('ended'));
  assert.equal(interruptions, 1);
});

test('the shortest accepted capture has the same duration at different microphone rates', async () => {
  for (const sampleRate of [16000, 44100, 48000]) {
    for (const durationMs of [70, 80]) {
      const capture = await startMockCapture(null, undefined, { sampleRate });
      capture.frame(0.1, Math.floor(sampleRate * durationMs / 1000));
      const result = await capture.recorder.stop();
      assert.equal(Boolean(result), durationMs === 80);
    }
  }
});
