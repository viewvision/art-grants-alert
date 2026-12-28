// 컨셉: 사용자의 키워드로 "감성적인 일상" 배경영상을 만든다.
// 여백이 많고, 요소는 한두 개만, 사람은 절대 나오지 않게 규칙을 고정한다.

// 시간대/빛: 감성의 대부분은 빛이 만든다
const LIGHTS = {
  morning: { label: '아침 햇살', en: 'soft early morning sunlight, gentle warm light beams, fresh airy mood' },
  afternoon: { label: '나른한 오후', en: 'lazy afternoon light, long soft window shadows slowly shifting on a plain wall' },
  sunset: { label: '해질녘', en: 'golden hour sunset glow, warm amber light, quiet nostalgic mood' },
  cloudy: { label: '흐린 날', en: 'overcast diffused daylight, muted soft tones, calm and still' },
  rainy: { label: '비 오는 날', en: 'rainy day, raindrops sliding down a window, soft grey light, cozy melancholy' },
  night: { label: '밤 조명', en: 'quiet night, a single warm lamp glow, deep soft shadows, intimate mood' },
  dawn: { label: '새벽', en: 'blue hour before dawn, cool faint light, hushed and lonely mood' },
};

const PALETTES = {
  auto: { label: '자동', en: '' },
  pastel: { label: '파스텔', en: 'soft pastel color palette' },
  warm: { label: '따뜻한', en: 'warm beige and peach tones' },
  cool: { label: '차분한 블루', en: 'calm desaturated blue tones' },
  mono: { label: '흑백', en: 'black and white film photograph' },
  film: { label: '필름', en: 'faded film color, subtle grain, slightly lifted blacks' },
};

const MOTIONS = {
  still: { label: '거의 정지', en: 'locked-off static camera, almost still, only the faintest natural movement' },
  gentle: { label: '은은하게', en: 'static camera, subtle natural movement such as light shifting, curtain swaying, steam rising or leaves trembling' },
  drift: { label: '천천히 이동', en: 'very slow gentle camera drift' },
};

// 자주 쓰일 일상 키워드는 영어로 바꿔서 모델이 정확히 알아듣게 한다. 목록에 없는 말은 그대로 넘긴다.
const KEYWORDS = {
  커피: 'a cup of coffee', 커피잔: 'a cup of coffee', 차: 'a cup of tea', 창가: 'by a window', 창문: 'a window',
  커튼: 'sheer white curtain', 햇살: 'sunlight', 그림자: 'soft shadows', 꽃: 'a single flower', 꽃병: 'a small vase with a flower',
  화분: 'a small potted plant', 식물: 'a green plant', 책: 'an open book', 노트: 'a notebook', 편지: 'a handwritten letter',
  침대: 'a neatly made bed with white sheets', 이불: 'soft white bedsheets', 책상: 'a simple wooden desk', 의자: 'a single chair',
  테이블: 'a small table', 바다: 'a calm sea', 파도: 'gentle waves', 하늘: 'an open sky', 구름: 'slow drifting clouds',
  노을: 'sunset sky', 비: 'rain', 눈: 'falling snow', 바람: 'a light breeze', 나무: 'a single tree', 나뭇잎: 'leaves',
  벚꽃: 'cherry blossom petals', 단풍: 'autumn leaves', 길: 'an empty quiet street', 골목: 'an empty narrow alley',
  카페: 'a quiet empty cafe corner', 기차: 'a view from a train window', 버스: 'a view from a bus window', 산책: 'a quiet walking path',
  공원: 'an empty park bench', 벤치: 'an empty bench', 촛불: 'a lit candle', 조명: 'a warm lamp', 스탠드: 'a desk lamp',
  레코드: 'a record player', 음악: 'a record player', 빵: 'fresh bread on a plate', 케이크: 'a small slice of cake',
  고양이: 'a sleeping cat', 강아지: 'a resting dog', 달: 'the moon', 별: 'stars', 호수: 'a still lake', 숲: 'a quiet forest',
  방: 'a minimal empty room', 거울: 'a small mirror', 물: 'a glass of water', 와인: 'a glass of wine', 우산: 'an umbrella',
};

// 컨셉 고정 규칙
const CONCEPT_RULES =
  'A quiet, emotional everyday moment. Minimalist composition with only one or two simple elements; ' +
  'most of the frame (over 60%) is empty negative space such as a plain wall, sky, floor or soft out-of-focus background. ' +
  'Absolutely no people, no faces, no hands, no human silhouettes. Shallow depth of field, natural light, ' +
  'film photography aesthetic, calm and lingering mood.';

const FORMAT_RULES =
  'Vertical 9:16 background video for an Instagram story. No text, no letters, no logos, no watermark. ' +
  'Keep the center area clean so text can be placed over it. Seamless loop-friendly motion, high quality.';

const NEGATIVE =
  'people, person, human, face, hands, body, silhouette, crowd, text, letters, words, captions, logo, watermark, ' +
  'busy, cluttered, many objects, complex background, fast motion, camera shake, saturated neon, blurry, low quality, distorted, flicker';

const MAX_KEYWORDS = 5;
const MAX_KEYWORD_LEN = 30;

function pick(table, key, fallback) {
  return Object.prototype.hasOwnProperty.call(table, key) ? table[key] : table[fallback];
}

// "커피, 창가 햇살" → ['커피', '창가 햇살']; 쉼표/줄바꿈/# 으로 구분, 최대 5개
function parseKeywords(input) {
  const raw = Array.isArray(input) ? input : String(input || '').split(/[,，\n#]+/);
  const seen = new Set();
  const out = [];
  for (const k of raw) {
    const w = String(k).replace(/\s+/g, ' ').trim().slice(0, MAX_KEYWORD_LEN);
    if (w && !seen.has(w)) { seen.add(w); out.push(w); }
    if (out.length >= MAX_KEYWORDS) break;
  }
  return out;
}

function translateKeyword(k) {
  if (Object.prototype.hasOwnProperty.call(KEYWORDS, k)) return KEYWORDS[k];
  // "창가 햇살"처럼 띄어 쓴 경우 단어별로 바꿔 본다
  const words = k.split(' ');
  if (words.length > 1 && words.every((w) => Object.prototype.hasOwnProperty.call(KEYWORDS, w))) {
    return words.map((w) => KEYWORDS[w]).join(', ');
  }
  return k;
}

function buildPrompt({ keywords, description, light, palette, motion } = {}) {
  const kws = parseKeywords(keywords ?? description);
  const l = pick(LIGHTS, light, 'afternoon');
  const p = pick(PALETTES, palette, 'auto');
  const mo = pick(MOTIONS, motion, 'gentle');
  const subject = kws.length ? `Subject: ${kws.map(translateKeyword).join(', ')}` : 'Subject: a quiet corner of an ordinary day';
  const parts = [subject, CONCEPT_RULES, l.en, p.en, mo.en, FORMAT_RULES].filter(Boolean);
  return { prompt: parts.join('. ').replace(/\.\./g, '.'), negativePrompt: NEGATIVE, keywords: kws };
}

function options() {
  const strip = (t) => Object.fromEntries(Object.entries(t).map(([k, v]) => [k, v.label]));
  return {
    lights: strip(LIGHTS),
    palettes: strip(PALETTES),
    motions: strip(MOTIONS),
    suggestions: ['커피', '창가', '커튼', '꽃병', '책', '비', '바다', '하늘', '골목', '촛불', '고양이', '벚꽃'],
    maxKeywords: MAX_KEYWORDS,
  };
}

module.exports = { buildPrompt, parseKeywords, options, MAX_KEYWORDS };
