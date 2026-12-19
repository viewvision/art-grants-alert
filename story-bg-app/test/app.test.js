const test = require('node:test');
const assert = require('node:assert');
const http = require('node:http');
const { buildPrompt, parseKeywords, options } = require('../lib/prompt');

test('키워드 기반 감성 일상 프롬프트: 여백·요소 적음·인물 없음 규칙이 항상 붙는다', () => {
  const { prompt, negativePrompt, keywords } = buildPrompt({ keywords: '커피, 창가 햇살, 낯선단어', light: 'rainy', palette: 'film', motion: 'gentle' });
  assert.deepEqual(keywords, ['커피', '창가 햇살', '낯선단어']);
  assert.match(prompt, /a cup of coffee/);
  assert.match(prompt, /by a window, sunlight/);
  assert.match(prompt, /낯선단어/);
  assert.match(prompt, /negative space/);
  assert.match(prompt, /one or two simple elements/);
  assert.match(prompt, /no people/);
  assert.match(prompt, /rainy day/);
  assert.match(prompt, /9:16/);
  assert.match(negativePrompt, /people/);
  assert.match(negativePrompt, /cluttered/);
});

test('키워드는 중복 제거, 최대 5개, 모르는 선택값은 기본값', () => {
  const kws = parseKeywords('비, 비, 바다,하늘\n#별, 달, 숲, 호수');
  assert.deepEqual(kws, ['비', '바다', '하늘', '별', '달']);
  assert.equal(parseKeywords('').length, 0);
  const { prompt } = buildPrompt({ light: '__proto__', palette: 'x', motion: 'y' });
  assert.match(prompt, /ordinary day/);
  assert.match(prompt, /afternoon/);
});

test('옵션 목록은 한글 라벨과 추천 키워드를 준다', () => {
  const o = options();
  assert.equal(o.lights.rainy, '비 오는 날');
  assert.equal(o.palettes.auto, '자동');
  assert.ok(o.suggestions.includes('커피'));
});

function listen(server) {
  return new Promise((r) => server.listen(0, () => r(`http://127.0.0.1:${server.address().port}`)));
}

test('AI 모드: 요청 → 상태 확인 → 영상 받기', async () => {
  // fal.ai 흉내 서버
  let polls = 0;
  let submitted;
  const fake = http.createServer((req, res) => {
    let body = '';
    req.on('data', (c) => (body += c));
    req.on('end', () => {
      const base = `http://127.0.0.1:${fake.address().port}`;
      res.setHeader('Content-Type', 'application/json');
      if (req.method === 'POST') {
        submitted = { auth: req.headers.authorization, path: req.url, input: JSON.parse(body) };
        return res.end(JSON.stringify({ request_id: 'r1', status_url: `${base}/s`, response_url: `${base}/out` }));
      }
      if (req.url === '/s') return res.end(JSON.stringify({ status: ++polls < 2 ? 'IN_PROGRESS' : 'COMPLETED' }));
      if (req.url === '/out') return res.end(JSON.stringify({ video: { url: `${base}/v.mp4` } }));
      if (req.url === '/v.mp4') { res.setHeader('Content-Type', 'video/mp4'); return res.end('MP4DATA'); }
      res.statusCode = 404; res.end('{}');
    });
  });
  const fakeBase = await listen(fake);

  const { createFalProvider } = require('../lib/fal');
  const provider = createFalProvider({ key: 'k', model: 'm/x' });
  // queue.fal.run 대신 흉내 서버로 보낸다
  const realFetch = global.fetch;
  global.fetch = (url, init) => realFetch(String(url).replace('https://queue.fal.run', fakeBase), init);
  try {
    const job = await provider.submit({ prompt: 'p', negativePrompt: 'n', duration: 5 });
    assert.equal(submitted.auth, 'Key k');
    assert.equal(submitted.path, '/m/x');
    assert.equal(submitted.input.aspect_ratio, '9:16');
    assert.equal(submitted.input.duration, '5');
    assert.equal((await provider.status(job)).state, 'running');
    const done = await provider.status(job);
    assert.equal(done.state, 'done');
    assert.equal(done.videoUrl, `${fakeBase}/v.mp4`);
  } finally {
    global.fetch = realFetch;
    fake.close();
  }
});

test('서버: 키가 없으면 데모 모드, 정적 파일 제공, 경로 탈출 차단', async () => {
  delete process.env.FAL_KEY;
  delete require.cache[require.resolve('../server')];
  const { server } = require('../server');
  const base = await listen(server);
  try {
    const cfg = await (await fetch(`${base}/api/config`)).json();
    assert.equal(cfg.mode, 'demo');
    assert.deepEqual(cfg.durations, [5, 10]);
    const html = await fetch(`${base}/`);
    assert.equal(html.status, 200);
    assert.match(await html.text(), /스토리 배경 AI/);
    const gen = await fetch(`${base}/api/generate`, { method: 'POST', body: '{}' });
    assert.equal(gen.status, 400);
    const esc = await fetch(`${base}/..%2Fserver.js`);
    assert.notEqual(esc.status, 200);
  } finally {
    server.close();
  }
});
