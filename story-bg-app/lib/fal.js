// fal.ai 큐 API로 텍스트→영상 생성 요청/상태확인/결과조회를 한다.
// 문서: https://fal.ai/docs (queue.fal.run)

const QUEUE = 'https://queue.fal.run';

function headers(key) {
  return { Authorization: `Key ${key}`, 'Content-Type': 'application/json' };
}

async function call(url, key, init = {}) {
  const res = await fetch(url, { ...init, headers: headers(key) });
  const text = await res.text();
  let body;
  try { body = JSON.parse(text); } catch { body = { raw: text }; }
  if (!res.ok) {
    const msg = body.detail ? JSON.stringify(body.detail) : text.slice(0, 300);
    throw new Error(`fal.ai ${res.status}: ${msg}`);
  }
  return body;
}

function createFalProvider({ key, model }) {
  return {
    name: 'fal',
    model,
    async submit({ prompt, negativePrompt, duration }) {
      const input = {
        prompt,
        negative_prompt: negativePrompt,
        aspect_ratio: '9:16',
        duration: String(duration),
      };
      const r = await call(`${QUEUE}/${model}`, key, { method: 'POST', body: JSON.stringify(input) });
      // status_url/response_url은 모델 경로가 축약될 수 있으므로 fal이 돌려준 값을 그대로 쓴다.
      return { id: r.request_id, statusUrl: r.status_url, responseUrl: r.response_url };
    },
    async status(job) {
      const s = await call(job.statusUrl, key);
      if (s.status !== 'COMPLETED') return { state: s.status === 'IN_QUEUE' ? 'queued' : 'running' };
      const out = await call(job.responseUrl, key);
      const url = out.video && out.video.url;
      if (!url) return { state: 'failed', error: '결과에 영상 URL이 없습니다' };
      return { state: 'done', videoUrl: url };
    },
  };
}

module.exports = { createFalProvider };
