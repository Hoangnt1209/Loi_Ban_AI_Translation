const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const test = require('node:test');
const { createContext, SourceTextModule, SyntheticModule } = require('node:vm');

async function loadTranslatorModule(fetch, adapters = {}, timers = { setTimeout, clearTimeout }, speech = {}) {
  const context = createContext({
    window: {
      AndroidLlama: {
        isAiReady: () => true,
        isRunning: () => true,
        getModelPath: () => 'hmong-sailor2-1b-v4.1-q8_0.gguf',
        ...adapters,
      },
      ...speech.window,
    },
    console: { log() {}, warn() {} },
    TextDecoder,
    AbortController,
    ...timers,
    fetch: (url, options) => url === './audio/manifest.json'
      ? (speech.loadManifest ? speech.loadManifest() : Response.json(speech.manifest || []))
      : fetch(url, options),
  });
  const source = readFileSync(join(__dirname, '../js/services/translatorService.js'), 'utf8');
  const module = new SourceTextModule(source, { context });
  const settings = new SyntheticModule(['settingsService'], function () {
    this.setExport('settingsService', { getSettings: () => ({ speechRate: 0.85 }) });
  }, { context });
  await module.link(() => settings);
  await module.evaluate();
  return module.namespace;
}

function sseStream(chunks, complete = true) {
  const body = chunks
    .map(content => `data: ${JSON.stringify({ choices: [{ delta: { content } }] })}\n\n`)
    .join('') + (complete ? 'data: [DONE]\n\n' : '');
  return new Response(body, { status: 200, headers: { 'Content-Type': 'text/event-stream' } });
}

test('buildQwenMessages emits pure ChatML prompts without hardcoded glossary hints', async () => {
  const { buildQwenMessages, MVN_SYSTEM_PROMPT } = await loadTranslatorModule(async () => assert.fail('no fetch'));
  const v2m = buildQwenMessages('Tôi muốn mua hai con lợn.', 'vi_to_hmong');
  assert.equal(v2m[0].role, 'system');
  assert.equal(v2m[0].content, MVN_SYSTEM_PROMPT);
  assert.equal(v2m[1].content, 'Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\nTôi muốn mua hai con lợn.');
  assert.doesNotMatch(v2m[1].content, /Thuật ngữ tham khảo/u);

  const m2v = buildQwenMessages('Cur xar zuôr oz tuk buô.', 'hmong_to_vi');
  assert.equal(m2v[1].content, 'Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\nCur xar zuôr oz tuk buô.');

  const strict = buildQwenMessages('Cur xar zuôr oz tuk buô.', 'hmong_to_vi', true);
  assert.match(strict[1].content, /Chỉ trả lời bằng tiếng Việt có dấu/u);
});

test('everyday officer and citizen sentences route directly to neural LLM (no hardcoded bypass)', async () => {
  const requests = [];
  const { translatorService } = await loadTranslatorModule(async (url, opts) => {
    requests.push({ url, body: JSON.parse(opts.body) });
    return sseStream(['Cur xar ', 'zuôr oz tuk buô.'], true);
  });
  const tokens = [];
  const result = await translatorService.translateStream('Tôi muốn mua hai con lợn.', 'vi_to_hmong', {
    onToken: (tok, full) => tokens.push([tok, full]),
  });
  assert.equal(requests.length, 1);
  assert.equal(requests[0].url, 'http://127.0.0.1:8080/v1/chat/completions');
  assert.equal(requests[0].body.stream, true);
  assert.equal(requests[0].body.temperature, 0.0);
  assert.equal(result.source, 'native_on_device_ai');
  assert.equal(result.translation, 'Cur xar zuôr oz tuk buô.');
  assert.ok(tokens.some(([, full]) => full === 'Cur xar zuôr oz tuk buô.'));
});

test('normalizeInputCase and normalizeSpokenVietnameseNumbers handle ASR text cleanly', async () => {
  const { normalizeInputCase, normalizeSpokenVietnameseNumbers } = await loadTranslatorModule(async () => assert.fail('no fetch'));
  assert.equal(normalizeInputCase('BÁC MANG CCCD VÀ MÃ OTP RA UBND XÃ'), 'Bác mang CCCD và mã OTP ra UBND xã');
  assert.equal(normalizeSpokenVietnameseNumbers('Sốt ba mươi chín độ rưỡi ngày mười lăm tháng tư'), 'Sốt 39,5 độ ngày 15 tháng 4');
  assert.equal(normalizeSpokenVietnameseNumbers('Bán được hai triệu năm đồng'), 'Bán được 2.500.000 đồng');
});

test('splitIntoTranslationChunks preserves natural 42-word sentences and splits long paragraphs cleanly', async () => {
  const { splitIntoTranslationChunks } = await loadTranslatorModule(async () => assert.fail('no fetch'));
  const medium = 'Sáng mai đúng bảy giờ ba mươi mời đại diện các hộ gia đình trong xóm ra nhà văn hóa họp bàn về công tác phòng cháy chữa cháy rừng mùa khô.';
  assert.deepEqual([...splitIntoTranslationChunks(medium, 42)], [medium]);

  const multi = `${medium} ${medium}`;
  const chunks = [...splitIntoTranslationChunks(multi, 42)];
  assert.equal(chunks.length, 2);
  assert.equal(chunks[0], medium);
  assert.equal(chunks[1], medium);
});

test('cleanLlamaTranslationOutput strips prefixes, CJK/Thai noise, and repetition loops', async () => {
  const { cleanLlamaTranslationOutput, isLikelyEnglishLeak } = await loadTranslatorModule(async () => assert.fail('no fetch'));
  assert.equal(cleanLlamaTranslationOutput('<think>abc</think>Bản dịch: Tôi đi chợ 市场 mua rau.'), 'Tôi đi chợ mua rau.');
  assert.equal(
    cleanLlamaTranslationOutput('Tôi đi chợ Tôi đi chợ Tôi đi chợ mua rau'),
    'Tôi đi chợ mua rau',
  );
  assert.equal(isLikelyEnglishLeak('Hello please go to the village with your family'), true);
  assert.equal(isLikelyEnglishLeak('Xin chào bà con trong bản hôm nay'), false);
});

test('translateStream retries once with strict Vietnamese prompt if English leaks on hmong_to_vi', async () => {
  let calls = 0;
  const { translatorService } = await loadTranslatorModule(async (_url, opts) => {
    calls++;
    const body = JSON.parse(opts.body);
    if (body.stream) {
      return sseStream(['Hello please go to the village with your family'], true);
    }
    assert.match(body.messages[1].content, /không dùng tiếng Anh/u);
    return Response.json({ choices: [{ message: { content: 'Xin chào bà con trong bản.' } }] });
  });
  const res = await translatorService.translateStream('Nhoz jông pêx xênhv.', 'hmong_to_vi');
  assert.equal(calls, 2);
  assert.equal(res.translation, 'Xin chào bà con trong bản.');
  assert.equal(res.source, 'native_on_device_ai');
});

test('translateStream respects AbortController cancellation without completing', async () => {
  const controller = new AbortController();
  const { translatorService } = await loadTranslatorModule(async () => sseStream(['Cur ', 'muk ', 'ciêz.'], true));
  const res = await translatorService.translateStream('Tôi đi chợ.', 'vi_to_hmong', {
    signal: controller.signal,
    onToken: () => controller.abort(),
    onComplete: () => assert.fail('aborted stream must not complete'),
  });
  assert.equal(res, undefined);
});

test('transcribe waits for cold-start recognizer and routes async native ASR results cleanly', async () => {
  const listeners = new Set();
  const requests = [];
  const states = ['loading', 'ready'];
  const { translatorService } = await loadTranslatorModule(
    async () => assert.fail('offline ASR'),
    {
      getSpeechRecognizerState: () => states.shift() ?? 'ready',
      transcribeWavAsync(id, wav, direction) {
        requests.push({ id, wav, direction });
      },
    },
    { setTimeout: (fn, ms) => (ms <= 1000 ? fn() : setTimeout(fn, ms)), clearTimeout },
    {
      window: {
        addEventListener: (_, listener) => listeners.add(listener),
        removeEventListener: (_, listener) => listeners.delete(listener),
      },
    },
  );
  translatorService.blobToBase64 = async audio => audio.base64;
  let waited = false;
  const pending = translatorService.transcribe({ size: 1024, base64: 'wav-mvn' }, 'hmong_to_vi', {
    onWaiting: () => { waited = true; },
  });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(waited, true);
  assert.equal(requests.length, 1);
  for (const listener of listeners) {
    listener({
      detail: {
        id: requests[0].id,
        result: { text: 'alpha beta gamma', needsReview: true, uncertainWords: 'beta' },
      },
    });
  }
  const out = await pending;
  assert.equal(out.text, 'alpha beta gamma');
  assert.equal(out.needsReview, true);
  assert.match(out.errorMessage, /“beta”/u);
});

test('speak uses bundled native Hmong audio when matched and stops cleanly', async () => {
  const played = [];
  const listeners = new Set();
  const { translatorService } = await loadTranslatorModule(
    async () => assert.fail('unexpected fetch'),
    {
      playNativeAudioFile(path, id) {
        played.push(path);
        setImmediate(() => {
          for (const l of listeners) l({ detail: { id, status: 'played' } });
        });
        return true;
      },
      stopSpeaking() { played.push('stopped'); },
    },
    undefined,
    {
      manifest: [{ id: '1', vi: 'Xin chào', hmong: 'Nhoz jông', filename: 'hello.wav', duration: 1.0 }],
      window: {
        addEventListener: (_, l) => listeners.add(l),
        removeEventListener: (_, l) => listeners.delete(l),
      },
    },
  );
  await translatorService.speak('Nhoz jông', 'hmn', 'Xin chào');
  assert.deepEqual(played, ['audio/hello.wav']);
  translatorService.stopSpeaking();
  assert.equal(played.at(-1), 'stopped');
});

test('PAT-001 multi-turn context formats speaker-tagged bursts, enforces 4-turn/250-token cap, and keeps empty history standalone', async () => {
  const { buildQwenMessages, formatContextBlock } = await loadTranslatorModule(async () => assert.fail('no fetch'));
  assert.equal(formatContextBlock([]), '');
  const standalone = buildQwenMessages('Bác đi đâu?', 'vi_to_hmong', false, []);
  assert.equal(standalone[1].content, 'Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\nBác đi đâu?');

  const fiveTurns = [
    { direction: 'vi_to_hmong', role: 'officer', src: 'Chào bác.', tgt: 'Nhoz jông.' },
    { direction: 'vi_to_hmong', role: 'officer', src: 'Bác mất mấy con trâu?', tgt: 'Côx plox pêz tsơưx tuk tur?' },
    { direction: 'hmong_to_vi', role: 'citizen', src: 'Plox oz tuk.', tgt: 'Mất hai con trâu.' },
    { direction: 'vi_to_hmong', role: 'officer', src: 'Mất lúc mấy giờ?', tgt: 'Plox thâuv pêz tsơưx xour?' },
    { direction: 'hmong_to_vi', role: 'citizen', src: 'Thâuv chiêz xour.', tgt: 'Lúc năm giờ.' },
  ];
  const block = formatContextBlock(fiveTurns);
  assert.match(block, /^Ngữ cảnh hội thoại gần nhất:/u);
  assert.doesNotMatch(block, /Chào bác\./u); // oldest 5th turn trimmed
  assert.match(block, /- Cán bộ \(VI\): Bác mất mấy con trâu\? \| MVN: Côx plox pêz tsơưx tuk tur\?/u);
  assert.match(block, /- Bà con \(MVN\): Plox oz tuk\. \| VI: Mất hai con trâu\./u);

  const msgs = buildQwenMessages('Nưk đeiv xơưx đêr?', 'hmong_to_vi', false, fiveTurns);
  assert.ok(msgs[1].content.startsWith('Ngữ cảnh hội thoại gần nhất:\n'));
  assert.ok(msgs[1].content.endsWith('Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\nNưk đeiv xơưx đêr?'));

  // 250-token budget cap drops oldest long turns cleanly (each longTurn ~273 est tokens > 250)
  const longTurn = {
    direction: 'vi_to_hmong',
    role: 'officer',
    src: 'Từ '.repeat(90).trim(),
    tgt: 'Lơưr '.repeat(90).trim(),
  };
  const capped = formatContextBlock([longTurn, longTurn, fiveTurns[2]]);
  assert.doesNotMatch(capped, /Từ Từ/u);
  assert.match(capped, /Plox oz tuk\./u);
});

test('translateStream attaches contextHistory only to chunk 0 and translate honors explicit empty contextHistory', async () => {
  const bodies = [];
  const { translatorService } = await loadTranslatorModule(async (_url, opts) => {
    const body = JSON.parse(opts.body);
    bodies.push(body);
    if (body.stream) return sseStream(['Bản dịch.'], true);
    return Response.json({ choices: [{ message: { content: 'Dịch ngược độc lập.' } }] });
  });
  const hist = [{ direction: 'vi_to_hmong', role: 'officer', src: 'Chào bác.', tgt: 'Nhoz jông.' }];
  const medium = 'Sáng mai đúng bảy giờ ba mươi mời đại diện các hộ gia đình trong xóm ra nhà văn hóa họp bàn về công tác phòng cháy chữa cháy rừng mùa khô.';
  await translatorService.translateStream(`${medium} ${medium}`, 'vi_to_hmong', { contextHistory: hist });
  assert.equal(bodies.length, 2);
  assert.match(bodies[0].messages[1].content, /Ngữ cảnh hội thoại gần nhất:/u);
  assert.doesNotMatch(bodies[1].messages[1].content, /Ngữ cảnh hội thoại gần nhất:/u);

  // Back-translation audit explicitly passes empty contextHistory
  await translatorService.translate('Nhoz jông.', 'hmong_to_vi', { contextHistory: [] });
  assert.doesNotMatch(bodies[2].messages[1].content, /Ngữ cảnh hội thoại gần nhất:/u);
});

test('StreamingSpeechQueue handles 1-sentence intact, punctuated multi-sentence early playback, unpunctuated ASR run-ons, and cancellation', async () => {
  const { StreamingSpeechQueue } = await loadTranslatorModule(async () => assert.fail('no fetch'));

  // 1. Single short sentence without comma: never chopped mid-stream, speaks once at finish() with skipManifest=false
  const spoken1 = [];
  const q1 = new StreamingSpeechQueue(async (text, lang, orig, _r, opts) => {
    spoken1.push({ text, lang, orig, skipManifest: Boolean(opts?.skipManifest) });
  }, () => {}, { lang: 'hmn', originalText: 'Cảm ơn bà con đã hợp tác.' });
  q1.feed('Uô tsâus ');
  q1.feed('Uô tsâus pox nhuôs tưz paz côngz.');
  assert.equal(spoken1.length, 0);
  await q1.finish('Uô tsâus pox nhuôs tưz paz côngz.');
  assert.deepEqual(spoken1, [
    { text: 'Uô tsâus pox nhuôs tưz paz côngz.', lang: 'hmn', orig: 'Cảm ơn bà con đã hợp tác.', skipManifest: false },
  ]);

  // 2. Multi-sentence punctuated: sentence 1 speaks IMMEDIATELY before sentence 2 completes
  const spoken2 = [];
  const q2 = new StreamingSpeechQueue(async (text, _l, _o, _r, opts) => {
    spoken2.push({ text, skipManifest: Boolean(opts?.skipManifest) });
  }, () => {}, { lang: 'hmn', originalText: 'multi' });
  q2.feed('Cur zos công an tỉnh Cao Bằng. H');
  assert.equal(spoken2.length, 1);
  assert.equal(spoken2[0].text, 'Cur zos công an tỉnh Cao Bằng.');
  assert.equal(spoken2[0].skipManifest, true);
  q2.feed('Cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. C');
  await q2.finish('Cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. Côx puôk tưz đăng cir lơưv?');
  assert.deepEqual(spoken2.map(s => s.text), [
    'Cur zos công an tỉnh Cao Bằng.',
    'Hnuz no cur chơư côx đăng cir VNeID.',
    'Côx puôk tưz đăng cir lơưv?',
  ]);

  // 3. Unpunctuated ASR run-on: never chops short/medium phrases mid-sentence (prevents breathy pauses);
  //    splits only at natural 2-word clause starters ('hnuz no', 'côx puôk') once >= 15 words accumulate.
  const spoken3 = [];
  const q3 = new StreamingSpeechQueue(async (text) => { spoken3.push(text); }, () => {}, { lang: 'hmn' });
  q3.feed('Nhoz jông cur zos công an tỉnh Cao ');
  assert.deepEqual(spoken3, []);
  q3.feed('Nhoz jông cur zos công an tỉnh Cao Bằng hnuz no cur chơư côx đăng cir VNeID côx puôk tưz nênhs hênhr ');
  await q3.finish('Nhoz jông cur zos công an tỉnh Cao Bằng hnuz no cur chơư côx đăng cir VNeID côx puôk tưz nênhs hênhr');
  assert.deepEqual(spoken3, [
    'Nhoz jông cur zos công an tỉnh Cao Bằng',
    'hnuz no cur chơư côx đăng cir VNeID côx puôk tưz nênhs hênhr',
  ]);

  // 3a. Punctuated clause with person name must NEVER cut mid-phrase before the comma
  const spoken3a = [];
  const q3a = new StreamingSpeechQueue(async (text) => { spoken3a.push(text); }, () => {}, { lang: 'hmn' });
  q3a.feed('Nhoz jông cur luz bê hu uô Nguyễn Thành ');
  assert.deepEqual(spoken3a, []);
  q3a.feed('Nhoz jông cur luz bê hu uô Nguyễn Thành Hùng, côx puôk ');
  assert.deepEqual(spoken3a, ['Nhoz jông cur luz bê hu uô Nguyễn Thành Hùng,']);
  await q3a.finish('Nhoz jông cur luz bê hu uô Nguyễn Thành Hùng, côx puôk tuôx zênhv kriê txos côx tuk khênhx? Cur zos Võ Thành Bằng.');
  assert.deepEqual(spoken3a, [
    'Nhoz jông cur luz bê hu uô Nguyễn Thành Hùng,',
    'côx puôk tuôx zênhv kriê txos côx tuk khênhx? Cur zos Võ Thành Bằng.',
  ]);

  // 3b. Short sentences (< 8 words, no comma) stay one intact utterance and keep the recorded-audio path.
  const spoken3b = [];
  const q3b = new StreamingSpeechQueue(async (text, _l, _o, _r, opts) => {
    spoken3b.push({ text, skipManifest: Boolean(opts?.skipManifest) });
  }, () => {}, { lang: 'hmn' });
  q3b.feed('Tsi tâu hâuk chơưr bia thâuv tsar.');
  assert.equal(spoken3b.length, 0);
  await q3b.finish('Tsi tâu hâuk chơưr bia thâuv tsar.');
  assert.deepEqual(spoken3b, [{ text: 'Tsi tâu hâuk chơưr bia thâuv tsar.', skipManifest: false }]);

  // 4. Numbers with dots/commas never trigger premature split
  const spoken4 = [];
  const q4 = new StreamingSpeechQueue(async (text) => { spoken4.push(text); }, () => {}, { lang: 'vi-VN' });
  q4.feed('Giá là 100.000 đồng và sốt 39,5 độ');
  assert.equal(spoken4.length, 0);
  await q4.finish('Giá là 100.000 đồng và sốt 39,5 độ');
  assert.deepEqual(spoken4, ['Giá là 100.000 đồng và sốt 39,5 độ']);

  // 5. Cancellation stops queued chunks immediately
  let stopCalled = 0;
  const spoken5 = [];
  let releaseFirst;
  const q5 = new StreamingSpeechQueue(async (text) => {
    spoken5.push(text);
    await new Promise(r => { releaseFirst = r; });
  }, () => { stopCalled++; }, { lang: 'hmn' });
  q5.feed('Nhoz jông cur zos công an. Hnuz no cur chơư côx. Côx puôk tưz?');
  assert.equal(spoken5.length, 1);
  q5.cancel();
  releaseFirst();
  await q5.finish('Nhoz jông cur zos công an. Hnuz no cur chơư côx. Côx puôk tưz?');
  assert.equal(stopCalled, 1);
  assert.equal(spoken5.length, 1);

  // 6. Zero-Rebuffering Early Flush: skip tiny 2-3 word greeting stub (prevents mid-sentence stall),
  //    flush once >= 5 words reach a comma (+ >= 2 words after), and pre-synthesize chunk 2 in RAM while chunk 1 plays!
  const spoken6 = [];
  const preSynthed = [];
  let releaseChunk1;
  const q6 = new StreamingSpeechQueue(
    async (text, _l, _o, _r, opts) => {
      spoken6.push({ text, shortTail: Boolean(opts?.shortTail) });
      if (spoken6.length === 1) {
        await new Promise(r => { releaseChunk1 = r; });
      }
    },
    () => {},
    {
      lang: 'hmn',
      preSynthFn: (text, _l, opts) => { preSynthed.push({ text, shortTail: Boolean(opts?.shortTail) }); },
    },
  );
  // Short 2-3 word greeting before comma must NOT prematurely flush (avoids rebuffering stall!)
  q6.feed('Nhoz jông côx, cur');
  assert.equal(spoken6.length, 0);
  // Once >= 5 words reach a comma (+ >= 2 words after), chunk 1 flushes with rich ~2s audio cushion!
  q6.feed('Nhoz jông côx, cur zos công an xã, hnuz no ');
  assert.equal(spoken6.length, 1);
  assert.equal(spoken6[0].text, 'Nhoz jông côx, cur zos công an xã,');
  assert.equal(spoken6[0].shortTail, true);
  // While chunk 1 is STILL playing, sentence 2 arrives -> must trigger preSynthesize in background!
  q6.feed('Nhoz jông côx, cur zos công an xã, hnuz no cur chơư côx. H');
  assert.equal(preSynthed.length, 1);
  assert.equal(preSynthed[0].text, 'hnuz no cur chơư côx.');
  releaseChunk1();
  await q6.finish('Nhoz jông côx, cur zos công an xã, hnuz no cur chơư côx. Côx puôk tưz?');
  assert.deepEqual(spoken6.map(s => s.text), [
    'Nhoz jông côx, cur zos công an xã,',
    'hnuz no cur chơư côx.',
    'Côx puôk tưz?',
  ]);
  assert.equal(spoken6[2].shortTail, false); // final chunk keeps full tail!
});

test('mvnToRpa converts MVN-spelled Vietnamese loans cleanly without turning đăng cir into đăng kiv', () => {
  const { mvnToRpa } = require('../www/js/mvnToRpa.js');
  const rpa = mvnToRpa(
    'Nhoz jông, cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. Côx puôk tưz đăng cir lơưv?',
    'Xin chào, tôi là công an tỉnh Cao Bằng. Hôm nay tôi mời bạn đăng ký VNeID. Bạn đã đăng ký chưa?',
  );
  assert.match(rpa, /đăng ký VNeID/u);
  assert.doesNotMatch(rpa, /đăng kiv/iu);
  assert.match(mvnToRpa('Cur muk công an xar, zuôr 5 cir pox cưk.'), /công an xã/u);
  assert.match(mvnToRpa('Cur muk công an xar, zuôr 5 cir pox cưk.'), /5 kilo/u);
});
