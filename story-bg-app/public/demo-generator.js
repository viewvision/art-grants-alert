// 데모 모드: AI 키 없이도 시간·빛에 맞는 9:16 루프 배경을 캔버스로 그리고 영상으로 녹화한다.
// 모든 움직임은 영상 길이(T)를 주기로 하므로 처음과 끝이 이어져 자연스럽게 반복된다.
(function () {
  const W = 720, H = 1280, TAU = Math.PI * 2;

  // 시간·빛별 기본 색: [벽/하늘 위, 벽/하늘 아래, 빛 색]
  const LIGHT_COLORS = {
    morning: ['#f4efe6', '#e6dccb', '#fff4d6'],
    afternoon: ['#efe4d2', '#d9c7ad', '#ffe2b0'],
    sunset: ['#f2c9a0', '#b8766a', '#ffb070'],
    cloudy: ['#d9dcdf', '#b9bec4', '#f2f3f5'],
    rainy: ['#9aa5ae', '#5f6b75', '#cfd8df'],
    night: ['#1c1a22', '#0e0d12', '#ffc27a'],
    dawn: ['#7f93b3', '#3f4d6b', '#c9d6ef'],
  };
  // 색감 선택 시 덮어쓰기
  const PALETTE_TINT = { pastel: '#f6d6e0', warm: '#f3c9a5', cool: '#a9bdd6', mono: null, film: '#d8c7a2' };
  const MOTION_CYCLES = { still: 1, gentle: 1, drift: 2 };

  function rng(seed) {
    let s = seed >>> 0 || 1;
    return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  }
  function hexA(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  }

  // 여백이 많은 미니멀한 장면: 빈 벽/하늘 + 천천히 움직이는 빛 하나 + 아주 적은 입자
  function createScene({ light = 'afternoon', palette = 'auto', motion = 'gentle', duration = 5, seed = Date.now() }) {
    const [top, bottom, glow] = LIGHT_COLORS[light] || LIGHT_COLORS.afternoon;
    const tint = PALETTE_TINT[palette];
    const mono = palette === 'mono';
    const cycles = MOTION_CYCLES[motion] || 1;
    const amp = motion === 'still' ? 0.4 : 1;
    const r = rng(seed);
    const T = duration;
    const isNight = light === 'night';
    const windowX = 120 + r() * 300;

    const dust = Array.from({ length: isNight ? 10 : 22 }, () => ({ x: r() * W, y: r() * H, s: 1 + r() * 2.2, ph: r() * TAU, d: 1 + Math.floor(r() * 2) }));
    const drops = light === 'rainy' ? Array.from({ length: 28 }, () => ({ x: r() * W, y: r() * H, len: 30 + r() * 60, k: 1 + Math.floor(r() * 2) })) : [];

    function draw(ctx, t) {
      const p = (t % T) / T;
      const a = p * TAU * cycles;
      ctx.globalCompositeOperation = 'source-over';
      ctx.filter = 'none';

      const bg = ctx.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, top);
      bg.addColorStop(1, bottom);
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);
      if (tint) { ctx.fillStyle = hexA(tint, 0.18); ctx.fillRect(0, 0, W, H); }

      if (isNight) {
        // 한쪽 구석의 따뜻한 스탠드 불빛
        const fl = 1 + 0.03 * Math.sin(a * 3) * amp;
        const g = ctx.createRadialGradient(W * 0.78, H * 0.72, 0, W * 0.78, H * 0.72, 520 * fl);
        g.addColorStop(0, hexA(glow, 0.55));
        g.addColorStop(1, hexA(glow, 0));
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, W, H);
      } else if (light !== 'cloudy' && light !== 'dawn') {
        // 창문 모양 빛이 벽 위로 천천히 미끄러진다
        const shift = Math.sin(a) * 60 * amp;
        ctx.save();
        ctx.translate(windowX + shift, H * 0.18);
        ctx.transform(1, 0.18, -0.25, 1, 0, 0);
        ctx.fillStyle = hexA(glow, light === 'rainy' ? 0.18 : 0.42);
        ctx.filter = 'blur(18px)';
        for (const [x, y] of [[0, 0], [190, 0], [0, 290], [190, 290]]) ctx.fillRect(x, y, 170, 270);
        ctx.restore();
        ctx.filter = 'none';
        // 커튼처럼 흔들리는 그림자 한 줄
        ctx.fillStyle = 'rgba(0,0,0,0.06)';
        ctx.beginPath();
        ctx.moveTo(0, 0);
        for (let y = 0; y <= H; y += 40) ctx.lineTo(70 + Math.sin(y / 180 + a) * 18 * amp, y);
        ctx.lineTo(0, H);
        ctx.fill();
      } else {
        // 흐린 날/새벽: 아주 옅은 안개 띠
        const y = H * 0.55 + Math.sin(a) * 40 * amp;
        const g = ctx.createLinearGradient(0, y - 220, 0, y + 220);
        g.addColorStop(0, hexA(glow, 0));
        g.addColorStop(0.5, hexA(glow, 0.35));
        g.addColorStop(1, hexA(glow, 0));
        ctx.fillStyle = g;
        ctx.fillRect(0, y - 220, W, 440);
      }

      // 빗줄기 (주기 안에서 정수 바퀴만큼 내려와 루프가 끊기지 않음)
      ctx.strokeStyle = 'rgba(255,255,255,0.35)';
      ctx.lineWidth = 1.5;
      for (const d of drops) {
        const y = (d.y + p * H * d.k) % H;
        ctx.beginPath();
        ctx.moveTo(d.x, y);
        ctx.lineTo(d.x - 4, y + d.len);
        ctx.stroke();
      }

      // 빛 속을 떠다니는 먼지
      for (const q of dust) {
        const y = ((q.y - p * H * 0.25 * q.d * 4) % H + H) % H;
        const x = q.x + Math.sin(a + q.ph) * 14;
        ctx.fillStyle = hexA(isNight ? glow : '#ffffff', 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(a * 2 + q.ph)));
        ctx.beginPath();
        ctx.arc(x, y, q.s, 0, TAU);
        ctx.fill();
      }

      // 필름 느낌의 가장자리 어둡게
      const v = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.8);
      v.addColorStop(0, 'rgba(0,0,0,0)');
      v.addColorStop(1, 'rgba(0,0,0,0.25)');
      ctx.fillStyle = v;
      ctx.fillRect(0, 0, W, H);

      if (mono) {
        const img = ctx.getImageData(0, 0, W, H);
        const d = img.data;
        for (let i = 0; i < d.length; i += 4) { const g = d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11; d[i] = d[i + 1] = d[i + 2] = g; }
        ctx.putImageData(img, 0, 0);
      }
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
