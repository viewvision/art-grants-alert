// 데모 모드: AI 키 없이도 분위기에 맞는 9:16 루프 배경을 캔버스로 그리고 영상으로 녹화한다.
// 모든 움직임은 영상 길이(T)를 주기로 하므로 처음과 끝이 이어져 자연스럽게 반복된다.
(function () {
  const W = 720, H = 1280, TAU = Math.PI * 2;

  const MOOD_COLORS = {
    dreamy: ['#b8a1ff', '#ffb3e6', '#8fd3ff', '#2a1b4a'],
    calm: ['#9ad1d4', '#c7e8ca', '#f4e4c1', '#1d3b47'],
    neon: ['#ff2fd1', '#2fe6ff', '#7b2fff', '#07040f'],
    nature: ['#9bd770', '#f6e27f', '#4fae7b', '#13301f'],
    retro: ['#f2a65a', '#e0607e', '#f7d488', '#3a2418'],
    minimal: ['#e9e6e1', '#cfc8bf', '#a59d93', '#f4f2ee'],
    luxury: ['#d4af37', '#f5e6c4', '#8c6d2c', '#120e08'],
    party: ['#ff4d6d', '#ffd60a', '#3a86ff', '#1b0b2e'],
  };
  const PALETTE_COLORS = {
    pastel: ['#ffd1dc', '#c1e1ff', '#d9f2d0', '#3b3552'],
    warm: ['#ff8a5c', '#ff5d8f', '#ffc35c', '#2b0f1a'],
    cool: ['#4cc9f0', '#4361ee', '#80ffdb', '#0a1630'],
    mono: ['#ffffff', '#9a9a9a', '#d0d0d0', '#0b0b0b'],
    vivid: ['#ff006e', '#00f5d4', '#fee440', '#14001f'],
  };
  const MOTION_CYCLES = { slow: 1, medium: 2, dynamic: 3 };

  function rng(seed) {
    let s = seed >>> 0 || 1;
    return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  }
  function hexA(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  }

  function createScene({ mood = 'dreamy', palette = 'auto', motion = 'slow', duration = 5, seed = Date.now() }) {
    const colors = PALETTE_COLORS[palette] || MOOD_COLORS[mood] || MOOD_COLORS.dreamy;
    const [c1, c2, c3, base] = colors;
    const cycles = MOTION_CYCLES[motion] || 1;
    const r = rng(seed);
    const T = duration;

    const blobs = Array.from({ length: mood === 'minimal' ? 3 : 5 }, (_, i) => ({
      color: [c1, c2, c3][i % 3], x: r() * W, y: r() * H, ax: 80 + r() * 180, ay: 120 + r() * 260,
      rad: 260 + r() * 320, ph: r() * TAU, k: 1 + Math.floor(r() * 2),
    }));
    const pCount = { party: 90, dreamy: 60, nature: 45, neon: 26, retro: 0, minimal: 0, luxury: 30, calm: 24 }[mood] ?? 30;
    const parts = Array.from({ length: pCount }, () => ({
      x: r() * W, y: r() * H, size: mood === 'neon' ? 30 + r() * 70 : 2 + r() * 5,
      ph: r() * TAU, color: [c1, c2, c3][Math.floor(r() * 3)], drift: 0.5 + r(), rot: r() * TAU,
    }));

    function draw(ctx, t) {
      const p = (t % T) / T; // 0..1, 주기적
      const a = p * TAU * cycles;

      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = base;
      ctx.fillRect(0, 0, W, H);

      // 부드러운 색 덩어리
      ctx.globalCompositeOperation = mood === 'minimal' ? 'multiply' : 'lighter';
      for (const b of blobs) {
        const x = b.x + Math.sin(a * b.k + b.ph) * b.ax;
        const y = b.y + Math.cos(a + b.ph) * b.ay;
        const g = ctx.createRadialGradient(x, y, 0, x, y, b.rad);
        const alpha = mood === 'minimal' ? 0.35 : mood === 'neon' ? 0.45 : 0.55;
        g.addColorStop(0, hexA(b.color, alpha));
        g.addColorStop(1, hexA(b.color, 0));
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, W, H);
      }

      // 실크 물결 (고급)
      if (mood === 'luxury' || mood === 'calm') {
        ctx.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 6; i++) {
          ctx.beginPath();
          for (let x = 0; x <= W; x += 12) {
            const y = H * (0.3 + i * 0.09) + Math.sin(x / 140 + a + i) * 60 + Math.sin(x / 61 - a * 2 + i) * 14;
            x ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
          }
          ctx.strokeStyle = hexA(i % 2 ? c1 : c2, 0.18);
          ctx.lineWidth = 26 - i * 3;
          ctx.stroke();
        }
      }

      // 입자: 루프가 끊기지 않도록 이동량을 화면 높이의 정수배로 맞춘다
      ctx.globalCompositeOperation = mood === 'party' ? 'source-over' : 'lighter';
      for (const q of parts) {
        const dir = mood === 'party' || mood === 'nature' ? 1 : -1;
        const y = ((q.y + dir * p * H * Math.round(q.drift * cycles)) % H + H) % H;
        const x = q.x + Math.sin(a + q.ph) * 30;
        const tw = 0.5 + 0.5 * Math.sin(a * 2 + q.ph);
        if (mood === 'neon') {
          const g = ctx.createRadialGradient(x, y, 0, x, y, q.size);
          g.addColorStop(0, hexA(q.color, 0.35 * tw + 0.1));
          g.addColorStop(1, hexA(q.color, 0));
          ctx.fillStyle = g;
          ctx.fillRect(x - q.size, y - q.size, q.size * 2, q.size * 2);
        } else if (mood === 'party') {
          ctx.save();
          ctx.translate(x, y);
          ctx.rotate(q.rot + a * 2);
          ctx.fillStyle = q.color;
          ctx.fillRect(-q.size * 1.5, -q.size, q.size * 3, q.size * 2);
          ctx.restore();
        } else {
          ctx.fillStyle = hexA('#ffffff', 0.25 + 0.6 * tw);
          ctx.beginPath();
          ctx.arc(x, y, q.size, 0, TAU);
          ctx.fill();
        }
      }

      // 레트로 필름 그레인 + 비네팅
      ctx.globalCompositeOperation = 'source-over';
      if (mood === 'retro') {
        for (let i = 0; i < 1400; i++) {
          ctx.fillStyle = Math.random() < 0.5 ? 'rgba(255,255,255,.06)' : 'rgba(0,0,0,.08)';
          ctx.fillRect(Math.random() * W, Math.random() * H, 2, 2);
        }
      }
      const v = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75);
      v.addColorStop(0, 'rgba(0,0,0,0)');
      v.addColorStop(1, mood === 'minimal' ? 'rgba(0,0,0,0.08)' : 'rgba(0,0,0,0.45)');
      ctx.fillStyle = v;
      ctx.fillRect(0, 0, W, H);
    }

    return { draw, duration: T };
  }

  function pickMime() {
    const list = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'];
    return list.find((m) => window.MediaRecorder && MediaRecorder.isTypeSupported(m)) || '';
  }

  // 캔버스에 실시간으로 그리면서 녹화 → Blob 반환
  function record(canvas, scene, onProgress) {
    return new Promise((resolve, reject) => {
      if (!canvas.captureStream || !window.MediaRecorder) return reject(new Error('이 브라우저는 영상 녹화를 지원하지 않아요.'));
      const ctx = canvas.getContext('2d');
      const mime = pickMime();
      const stream = canvas.captureStream(30);
      const rec = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 6_000_000 } : undefined);
      const chunks = [];
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = () => resolve(new Blob(chunks, { type: rec.mimeType || 'video/webm' }));
      rec.onerror = (e) => reject(e.error || new Error('녹화 실패'));
      const start = performance.now();
      scene.draw(ctx, 0);
      rec.start(250);
      (function frame() {
        const t = (performance.now() - start) / 1000;
        if (t >= scene.duration) { scene.draw(ctx, scene.duration); rec.stop(); stream.getTracks().forEach((k) => k.stop()); return; }
        scene.draw(ctx, t);
        onProgress && onProgress(t / scene.duration);
        requestAnimationFrame(frame);
      })();
    });
  }

  window.DemoGenerator = { createScene, record, W, H };
})();
