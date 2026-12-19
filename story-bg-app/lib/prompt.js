// 사용자가 고른 분위기/색감/움직임 + 자유 입력을 AI 영상 모델용 영어 프롬프트로 조립한다.

const MOODS = {
  dreamy: { label: '몽환', en: 'dreamy, soft focus, floating light particles, ethereal haze' },
  calm: { label: '잔잔', en: 'calm, serene, slow gentle movement, peaceful atmosphere' },
  neon: { label: '네온', en: 'neon city lights, vibrant glow, cyberpunk night, bokeh' },
  nature: { label: '자연', en: 'natural landscape, sunlight through leaves, organic textures' },
  retro: { label: '레트로', en: 'retro film look, 35mm grain, warm vintage tones, light leaks' },
  minimal: { label: '미니멀', en: 'minimal abstract shapes, clean composition, lots of negative space' },
  luxury: { label: '고급', en: 'luxurious, silky fabric waves, elegant golden highlights' },
  party: { label: '파티', en: 'festive, confetti, sparkling lights, energetic celebration' },
};

const PALETTES = {
  auto: { label: '자동', en: '' },
  pastel: { label: '파스텔', en: 'pastel color palette' },
  warm: { label: '따뜻한', en: 'warm orange and pink tones' },
  cool: { label: '시원한', en: 'cool blue and teal tones' },
  mono: { label: '흑백', en: 'black and white monochrome' },
  vivid: { label: '쨍한', en: 'saturated vivid colors' },
};

const MOTIONS = {
  slow: { label: '느리게', en: 'very slow subtle motion, slow camera drift' },
  medium: { label: '보통', en: 'smooth moderate motion' },
  dynamic: { label: '역동적', en: 'dynamic flowing motion' },
};

// 스토리 배경으로 쓰기 위해 항상 붙는 조건: 세로, 글자/사람 없음, 가운데 비움, 루프하기 좋은 움직임
const BACKGROUND_RULES =
  'vertical 9:16 background video for an Instagram story, no text, no letters, no logos, no watermark, no people, ' +
  'uncluttered center area to leave room for overlaid text, seamless loop-friendly motion, high quality, cinematic';

const NEGATIVE =
  'text, letters, words, captions, subtitles, logo, watermark, people, faces, hands, blurry, low quality, distorted, flicker';

const MAX_USER_TEXT = 300;

function pick(table, key, fallback) {
  return Object.prototype.hasOwnProperty.call(table, key) ? table[key] : table[fallback];
}

function buildPrompt({ mood, palette, motion, description } = {}) {
  const m = pick(MOODS, mood, 'dreamy');
  const p = pick(PALETTES, palette, 'auto');
  const mo = pick(MOTIONS, motion, 'slow');
  const user = String(description || '').replace(/\s+/g, ' ').trim().slice(0, MAX_USER_TEXT);
  const parts = [user && `Scene: ${user}`, m.en, p.en, mo.en, BACKGROUND_RULES].filter(Boolean);
  return { prompt: parts.join('. '), negativePrompt: NEGATIVE };
}

function options() {
  const strip = (t) => Object.fromEntries(Object.entries(t).map(([k, v]) => [k, v.label]));
  return { moods: strip(MOODS), palettes: strip(PALETTES), motions: strip(MOTIONS) };
}

module.exports = { buildPrompt, options, MAX_USER_TEXT };
