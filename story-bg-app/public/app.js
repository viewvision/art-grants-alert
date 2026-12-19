(function () {
  const $ = (id) => document.getElementById(id);
  const state = { config: null, mood: 'dreamy', palette: 'auto', motion: 'slow', duration: 5, blob: null, busy: false };
  const HISTORY_KEY = 'storybg.history';

  const FALLBACK_CONFIG = {
    mode: 'demo', durations: [5, 10],
    moods: { dreamy: '몽환', calm: '잔잔', neon: '네온', nature: '자연', retro: '레트로', minimal: '미니멀', luxury: '고급', party: '파티' },
    palettes: { auto: '자동', pastel: '파스텔', warm: '따뜻한', cool: '시원한', mono: '흑백', vivid: '쨍한' },
    motions: { slow: '느리게', medium: '보통', dynamic: '역동적' },
  };

  function chips(containerId, entries, key) {
    const box = $(containerId);
    box.textContent = '';
    for (const [value, label] of entries) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.setAttribute('role', 'radio');
      b.textContent = label;
      b.dataset.value = value;
      b.addEventListener('click', () => { state[key] = isNaN(+value) ? value : +value; sync(); });
      box.appendChild(b);
    }
  }

  function sync() {
    for (const [id, key] of [['moods', 'mood'], ['palettes', 'palette'], ['motions', 'motion'], ['durations', 'duration']]) {
      for (const b of $(id).children) b.setAttribute('aria-checked', String(b.dataset.value === String(state[key])));
    }
  }

  function showError(msg) { $('error').textContent = msg; $('error').hidden = !msg; }
  function setBusy(on, text) {
    state.busy = on;
    $('generateBtn').disabled = on;
    $('againBtn').disabled = on;
    $('progress').hidden = !on;
    if (text) $('progressText').textContent = text;
  }

  function showVideo(blob) {
    state.blob = blob;
    const v = $('video');
    if (v.src) URL.revokeObjectURL(v.src);
    v.src = URL.createObjectURL(blob);
    v.hidden = false;
    $('canvas').hidden = true;
    $('empty').hidden = true;
    $('actions').hidden = false;
    v.play().catch(() => {});
  }

  function settings() {
    return { description: $('description').value.trim(), mood: state.mood, palette: state.palette, motion: state.motion, duration: state.duration };
  }

  async function generateDemo(s) {
    const canvas = $('canvas');
    $('video').hidden = true;
    canvas.hidden = false;
    $('empty').hidden = true;
    const scene = DemoGenerator.createScene({ ...s, seed: Math.floor(Math.random() * 1e9) });
    setBusy(true, '데모 배경을 녹화하는 중…');
    $('progress').classList.add('recording');
    try {
      const blob = await DemoGenerator.record(canvas, scene, (p) => { $('progressText').textContent = `녹화 중 ${Math.round(p * 100)}%`; });
      showVideo(blob);
    } finally {
      $('progress').classList.remove('recording');
    }
  }

  async function generateAI(s) {
    setBusy(true, 'AI에게 요청하는 중…');
    const res = await fetch('/api/generate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(s) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || '요청 실패');
    const started = Date.now();
    for (;;) {
      await new Promise((r) => setTimeout(r, 4000));
      const sec = Math.round((Date.now() - started) / 1000);
      const st = await (await fetch(`/api/jobs/${data.id}`)).json();
      if (st.state === 'done') {
        $('progressText').textContent = '영상 받는 중…';
        const v = await fetch(st.videoUrl);
        if (!v.ok) throw new Error('영상을 받지 못했어요.');
        return showVideo(await v.blob());
      }
      if (st.state === 'failed' || st.error) throw new Error(st.error || '생성 실패');
      $('progressText').textContent = `${st.state === 'queued' ? '대기열에서 기다리는 중' : 'AI가 영상을 만드는 중'}… ${sec}초 (보통 1~3분)`;
      if (sec > 600) throw new Error('시간이 너무 오래 걸려 중단했어요. 다시 시도해 주세요.');
    }
  }

  async function generate() {
    if (state.busy) return;
    showError('');
    const s = settings();
    saveHistory(s);
    $('phone').scrollIntoView({ behavior: 'smooth', block: 'center' });
    try {
      if (state.config.mode === 'ai') await generateAI(s);
      else await generateDemo(s);
    } catch (e) {
      showError(e.message || String(e));
    } finally {
      setBusy(false);
    }
  }

  function fileFromBlob() {
    const ext = state.blob.type.includes('mp4') ? 'mp4' : 'webm';
    return new File([state.blob], `story-background-${Date.now()}.${ext}`, { type: state.blob.type || 'video/mp4' });
  }

  function save() {
    if (!state.blob) return;
    const f = fileFromBlob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(f);
    a.download = f.name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }

  async function share() {
    if (!state.blob) return;
    const f = fileFromBlob();
    // 모바일에서는 공유 시트에 Instagram이 뜨고, 스토리를 고르면 바로 배경으로 들어간다.
    if (navigator.canShare && navigator.canShare({ files: [f] })) {
      try { await navigator.share({ files: [f] }); } catch (e) { if (e.name !== 'AbortError') showError('공유하지 못했어요. 저장 후 인스타에서 올려주세요.'); }
    } else {
      save();
      showError('이 기기에서는 바로 공유가 안 돼요. 영상을 저장했으니 인스타 스토리에서 불러와 주세요.');
    }
  }

  function loadHistory() { try { return JSON.parse(localStorage.getItem(HISTORY_KEY)) || []; } catch { return []; } }
  function saveHistory(s) {
    const list = loadHistory().filter((h) => JSON.stringify(h) !== JSON.stringify(s));
    list.unshift(s);
    localStorage.setItem(HISTORY_KEY, JSON.stringify(list.slice(0, 8)));
    renderHistory();
  }
  function renderHistory() {
    const ul = $('historyList');
    ul.textContent = '';
    const c = state.config;
    for (const h of loadHistory()) {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = `${h.description || '(설명 없음)'} · ${c.moods[h.mood] || ''} · ${c.palettes[h.palette] || ''} · ${h.duration}초`;
      b.addEventListener('click', () => {
        $('description').value = h.description || '';
        Object.assign(state, { mood: h.mood, palette: h.palette, motion: h.motion, duration: h.duration });
        sync();
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
      li.appendChild(b);
      ul.appendChild(li);
    }
  }

  async function init() {
    try { state.config = await (await fetch('/api/config')).json(); } catch { state.config = FALLBACK_CONFIG; }
    const c = state.config;
    const badge = $('modeBadge');
    badge.textContent = c.mode === 'ai' ? 'AI 생성' : '데모 모드';
    badge.classList.toggle('ai', c.mode === 'ai');
    chips('moods', Object.entries(c.moods), 'mood');
    chips('palettes', Object.entries(c.palettes), 'palette');
    chips('motions', Object.entries(c.motions), 'motion');
    chips('durations', c.durations.map((d) => [String(d), `${d}초`]), 'duration');
    sync();
    renderHistory();

    $('form').addEventListener('submit', (e) => { e.preventDefault(); generate(); });
    $('againBtn').addEventListener('click', generate);
    $('saveBtn').addEventListener('click', save);
    $('shareBtn').addEventListener('click', share);
    $('toggleSafe').addEventListener('change', (e) => { $('safeGuide').hidden = !e.target.checked; });
    $('toggleText').addEventListener('change', (e) => { $('sampleText').hidden = !e.target.checked; });

    if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
  }

  init();
})();
