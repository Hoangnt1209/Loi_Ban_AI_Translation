import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { setTimeout as wait } from 'node:timers/promises';

const [adbPath, serial, output, repeat = '3', timing = 'ready'] = process.argv.slice(2);
assert.ok(['ready', 'early'].includes(timing));
const packageName = 'vn.caobang.police.monglink';
const adb = (...args) => execFileSync(adbPath, ['-s', serial, ...args], { encoding: 'utf8' }).trim();
const port = 9237;
const fixture = new URL('../../vov4_crawler/data/asr_caobang_voices/evaluation_fixture.json', import.meta.url);
const cases = JSON.parse(await readFile(fixture, 'utf8'));
const text = cases.find(row => row.id === 'vov4_453545_032').text;
assert.equal(adb('shell', 'settings', 'get', 'global', 'airplane_mode_on'), '1');
assert.match(adb('shell', 'dumpsys', 'wifi'), /Wi-Fi is disabled/);

async function inspectFirstRequest(text, timing) {
  const startedAt = performance.now();
  const ready = new Promise((resolve, reject) => {
    const timer = setInterval(() => {
      const elapsedMs = Math.round(performance.now() - startedAt);
      if (window.AndroidLlama?.isAiReady()) {
        clearInterval(timer);
        resolve(elapsedMs);
      } else if (elapsedMs >= 90000) {
        clearInterval(timer);
        reject(Error('Native readiness timed out'));
      }
    }, 50);
  });
  if (timing === 'ready') await ready;
  const app = (await import('/js/services/translatorService.js')).translatorService;
  const translatorReadyAtSubmit = window.AndroidLlama.isRunning();
  const fetchLocal = window.fetch;
  const requests = [];
  window.fetch = async (...args) => {
    if (String(args[0]).endsWith('/v1/chat/completions')) {
      const evidence = { elapsedMs: Math.round(performance.now() - startedAt) };
      evidence.roleAdapterReady = window.AndroidLlama.hasRoleAdapter();
      requests.push(evidence);
      try {
        const response = await fetchLocal.apply(window, args);
        evidence.status = response.status;
        return response;
      } catch (error) {
        evidence.error = String(error);
        throw error;
      }
    }
    return fetchLocal.apply(window, args);
  };
  try {
    const result = await app.translateStream(text, 'hmong_to_vi');
    const totalMs = Math.round(performance.now() - startedAt);
    return {
      readySignalMs: await ready, translatorReadyAtSubmit,
      requests, source: result.source, error: result.errorMessage, translation: result.translation, totalMs,
    };
  } finally {
    window.fetch = fetchLocal;
  }
}

async function coldStart() {
  adb('shell', 'am', 'force-stop', packageName);
  const start = performance.now();
  adb('shell', 'am', 'start', '-n', packageName + '/.MainActivity');
  let pid = '';
  let socket;
  try {
    while (performance.now() - start < 15000) {
      try {
        pid ||= adb('shell', 'pidof', packageName);
        if (pid && !socket) adb('forward', 'tcp:' + port, 'localabstract:webview_devtools_remote_' + pid);
        const pages = await fetch('http://127.0.0.1:' + port + '/json/list',
          { signal: AbortSignal.timeout(1000) }).then(r => r.json());
        const page = pages.find(row => row.type === 'page' && row.url.startsWith('https://localhost'));
        if (page) {
          socket = new WebSocket(page.webSocketDebuggerUrl);
          await new Promise((resolve, reject) => {
            socket.addEventListener('open', resolve, { once: true });
            socket.addEventListener('error', reject, { once: true });
          });
          break;
        }
      } catch {
        socket?.close();
        socket = undefined;
      }
      await wait(100);
    }
    assert.equal(socket?.readyState, WebSocket.OPEN);
    // Capacitor can replace the initial document while the debugger attaches.
    await wait(500);
    const attachMs = Math.round(performance.now() - start);
    return await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(Error('Android startup replay timed out')), 110000);
      socket.addEventListener('message', ({ data }) => {
        const reply = JSON.parse(data);
        if (reply.id !== 1) return;
        clearTimeout(timer);
        if (reply.error || reply.result?.exceptionDetails) {
          reject(Error(JSON.stringify(reply.error || reply.result.exceptionDetails)));
        } else {
          resolve({ attachMs, ...reply.result.result.value });
        }
      });
      socket.send(JSON.stringify({
        id: 1, method: 'Runtime.evaluate',
        params: { expression: '(' + inspectFirstRequest.toString() + ')(' + JSON.stringify(text) + ',' +
            JSON.stringify(timing) + ')',
          awaitPromise: true, returnByValue: true },
      }));
    });
  } finally {
    socket?.close();
    if (pid) adb('forward', '--remove', 'tcp:' + port);
  }
}

const rows = [];
for (let index = 0; index < Number(repeat); index++) {
  const row = await coldStart();
  rows.push(row);
  console.log(JSON.stringify(row));
  await writeFile(output, JSON.stringify({ scope: 'App process cold start with models already installed, offline Android emulator.', timing, rows }, null, 2) + '\n');
}
assert.ok(rows.every(row => row.source === 'native_on_device_ai' && row.translation));
assert.ok(rows.every(row => row.requests[0]?.status === 200 && row.requests[0]?.roleAdapterReady));
if (timing === 'early') assert.ok(rows.some(row => !row.translatorReadyAtSubmit));
