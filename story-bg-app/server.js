// 인스타 스토리 배경영상 생성 앱 서버 (의존성 없음, Node 18+)
// FAL_KEY가 있으면 fal.ai로 실제 AI 영상을 만들고, 없으면 브라우저 데모 모드로 동작한다.

const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { Readable } = require('stream');
const { buildPrompt, options } = require('./lib/prompt');
const { createFalProvider } = require('./lib/fal');

const PORT = Number(process.env.PORT) || 3000;
const PUBLIC = path.join(__dirname, 'public');
const DEFAULT_MODEL = 'fal-ai/kling-video/v2.5-turbo/pro/text-to-video';
const ALLOWED_DURATIONS = [5, 10];
const JOB_TTL_MS = 6 * 60 * 60 * 1000;

const provider = process.env.FAL_KEY
  ? createFalProvider({ key: process.env.FAL_KEY, model: process.env.FAL_MODEL || DEFAULT_MODEL })
  : null;

const jobs = new Map(); // id -> { createdAt, provider job, state, videoUrl, error, prompt }

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.webmanifest': 'application/manifest+json',
  '.png': 'image/png',
};

function send(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(body));
}

function readJson(req, limit = 10_000) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (c) => {
      data += c;
      if (data.length > limit) { reject(new Error('too large')); req.destroy(); }
    });
    req.on('end', () => { try { resolve(data ? JSON.parse(data) : {}); } catch (e) { reject(e); } });
    req.on('error', reject);
  });
}

function sweep() {
  const now = Date.now();
  for (const [id, j] of jobs) if (now - j.createdAt > JOB_TTL_MS) jobs.delete(id);
}

async function handleApi(req, res, url) {
  if (req.method === 'GET' && url.pathname === '/api/config') {
    return send(res, 200, {
      mode: provider ? 'ai' : 'demo',
      model: provider ? provider.model : null,
      durations: ALLOWED_DURATIONS,
      ...options(),
    });
  }

  if (req.method === 'POST' && url.pathname === '/api/generate') {
    if (!provider) return send(res, 400, { error: 'AI 키가 설정되지 않아 데모 모드입니다.' });
    let body;
    try { body = await readJson(req); } catch { return send(res, 400, { error: '잘못된 요청입니다.' }); }
    const duration = ALLOWED_DURATIONS.includes(Number(body.duration)) ? Number(body.duration) : 5;
    const { prompt, negativePrompt } = buildPrompt(body);
    try {
      const pj = await provider.submit({ prompt, negativePrompt, duration });
      const id = crypto.randomUUID();
      sweep();
      jobs.set(id, { createdAt: Date.now(), pj, state: 'queued', prompt });
      return send(res, 202, { id, prompt });
    } catch (e) {
      console.error(e);
      return send(res, 502, { error: '영상 생성 요청에 실패했습니다.', detail: e.message });
    }
  }

  const m = url.pathname.match(/^\/api\/jobs\/([0-9a-f-]{36})(\/video)?$/);
  if (req.method === 'GET' && m) {
    const job = jobs.get(m[1]);
    if (!job) return send(res, 404, { error: '작업을 찾을 수 없습니다.' });

    if (m[2]) {
      // 브라우저에서 저장/공유할 수 있도록 같은 출처로 영상을 넘겨준다 (해당 작업의 결과 URL만).
      if (job.state !== 'done') return send(res, 409, { error: '아직 완성되지 않았습니다.' });
      const up = await fetch(job.videoUrl);
      if (!up.ok || !up.body) return send(res, 502, { error: '영상을 가져오지 못했습니다.' });
      res.writeHead(200, {
        'Content-Type': up.headers.get('content-type') || 'video/mp4',
        'Content-Disposition': 'inline; filename="story-background.mp4"',
      });
      return Readable.fromWeb(up.body).pipe(res);
    }

    if (job.state === 'queued' || job.state === 'running') {
      try {
        const s = await provider.status(job.pj);
        job.state = s.state;
        if (s.videoUrl) job.videoUrl = s.videoUrl;
        if (s.error) job.error = s.error;
      } catch (e) {
        console.error(e);
        job.state = 'failed';
        job.error = e.message;
      }
    }
    return send(res, 200, {
      id: m[1],
      state: job.state,
      error: job.error,
      videoUrl: job.state === 'done' ? `/api/jobs/${m[1]}/video` : undefined,
    });
  }

  return send(res, 404, { error: 'not found' });
}

function serveStatic(req, res, url) {
  const rel = url.pathname === '/' ? 'index.html' : decodeURIComponent(url.pathname).replace(/^\/+/, '');
  const file = path.normalize(path.join(PUBLIC, rel));
  if (!file.startsWith(PUBLIC + path.sep)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname.startsWith('/api/')) {
    handleApi(req, res, url).catch((e) => { console.error(e); send(res, 500, { error: '서버 오류' }); });
  } else {
    serveStatic(req, res, url);
  }
});

if (require.main === module) {
  server.listen(PORT, () => {
    console.log(`Story BG app: http://localhost:${PORT}  (mode: ${provider ? 'ai/' + provider.model : 'demo'})`);
  });
}

module.exports = { server };
