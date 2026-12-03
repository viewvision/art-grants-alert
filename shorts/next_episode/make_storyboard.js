// 다음 에피소드 스토리보드 (그림 없이 대사·지문) — 편집 가능한 PPTX
// 실행: node make_storyboard.js  →  storyboard_next_episode.pptx
const pptxgen = require("pptxgenjs");
const path = require("path");
const { applyTheme } = require("/root/.claude/skills/synced/ce2abee9-91b1-4046-b0dd-d56cb1afdeb1_7f9cef30-0a1d-4d02-a274-fc7146dac682/pptx/scripts/apply_theme.js");

const FONT = "맑은 고딕";
const THEME = {
  name: "Seoul Architects Storyboard",
  headFontFace: FONT,
  bodyFontFace: FONT,
  colors: {
    dk1: "1F2430", lt1: "FFFFFF", dk2: "2F3C7E", lt2: "F1F3F8",
    accent1: "2F6FDE", // 건축사
    accent2: "7A7F8C", // 의뢰인
    accent3: "E8822A", // 임대전문가
    accent4: "7B4FC4", // 지문·연출
    accent5: "D9DDE7", accent6: "2F3C7E",
    hlink: "2F6FDE", folHlink: "7B4FC4",
  },
};
const SPK = {
  "건축사": THEME.colors.accent1,
  "의뢰인": THEME.colors.accent2,
  "임대전문가": THEME.colors.accent3,
  "지문": THEME.colors.accent4,
};

// ---------------------------------------------------------------- 대본
// [화자, 대사, 지문·연출]  화자 "지문" = 대사 없는 연출 줄
const SCENES = [
  {
    no: 1, title: "오랜만의 연락", place: "채팅 / 전화",
    rows: [
      ["의뢰인", "안녕.. 하세요? 건축사님", ""],
      ["건축사", "누구?", "건축사 폰에 저장된 이름: \"건물 안사신 분\""],
      ["의뢰인", "그때 건물 사는거 포기한..ㅎㅎ", ""],
      ["건축사", "아 ㅎㅎ 그때 그..", "배경에 돈이 날리던 회상씬 (지난 에피소드)"],
      ["의뢰인", "제가 이번에는 신축을 ㅎㅎ\n임대도 잘되고 건물도 멋졌으면 좋겠어요!!\n아직 땅도 안샀는~~데 너무 빨리 연락했나요?", ""],
      ["건축사", "NO~ 이게 맞지!!\n오히려 GOOD. 땅을 한번 볼까요?\n사업계획부터 같이 GOGO", ""],
      ["의뢰인", "호호 역시 건축사님과는 말이 통할거라고 생각했어요.\n후보지는 두군데에요. 블라블라", ""],
      ["지문", "", "톡으로 땅의 위치와 이미지들이 쭈루룩"],
      ["건축사", "음. 딱봐도 이곳이 느좋.\n둘다 살펴보고 톡 드릴께요.", ""],
    ],
  },
  {
    no: 2, title: "후보지 검토 결과", place: "며칠 후 · 의뢰인과 대화",
    rows: [
      ["지문", "", "건축사 폰의 연락처 이름이 바뀐다\n'건물 안 사신 분' → '곧 땅 사실분'"],
      ["건축사", "똑똑", "사진 전송: 복잡한 서류들과 평면도 등 이미지들"],
      ["의뢰인", "똑똑??;;;\n건축사님 연식이 ㅋㅋㅋ", ""],
      ["건축사", "역시 여기가 낫겠어요. 아파트랑 학교가 가깝고 블라블라.....\n의원과 학원 중심으로 계획해보죠.", ""],
      ["의뢰인", "꺄악~ 건축사님 말씀은 참 믿음이가네요 호호", ""],
    ],
  },
  {
    no: 3, title: "임대전문가와 점검", place: "며칠 후 · 화상회의 (수요·면적·임대료 점검)",
    rows: [
      ["건축사", "롱탕임 노씨", "원문 표기 유지 (롱타임 노씨?)"],
      ["임대전문가", "오~ 안녕하십니까^^", ""],
      ["지문", "", "사진 전송: 도면과 지도 등"],
      ["건축사", "지금 의원하고 학원으로 계획 중\n요즘 어느정도 면적이 수요가 있나요?", ""],
      ["임대전문가", "학원은 좀 더 넓게 원해요.\n임대료는 최근 계약 사례로 보면 블라블라", ""],
      ["건축사", "(생각) 학원면적과 의원 면적을 좀 조정하면 되겠고,\n임대수요를 늘리려면 주변건물보다 차별성을...", "임대전문가가 말하는 중에 건축사 생각 말풍선"],
    ],
  },
  {
    no: 4, title: "최종 계획 전달", place: "며칠 후 · 의뢰인과 대화",
    rows: [
      ["건축사", "똑.", "쓴 후 삭제"],
      ["의뢰인", "안녕하세요 건축사님~\n건축사님 연락만 기다리고 있었잖아요.", ""],
      ["건축사", "하이염.", "사진 전송: 톡으로 이미지들이 쭈루룩"],
      ["건축사", "의원·학원 면적은 이렇쿵저렇쿵.\n공사비랑 대출, 공실까지 넣었어요.", ""],
      ["건축사", "외관은 이렇쿵저렁쿵 간판은 이렇게 달고.", ""],
      ["의뢰인", "간판달면 밤티 날줄 알았는데... 프필 바꿔야지.", "톡에 건축사가 준 이미지로 의뢰인 프로필 사진 변경"],
      ["의뢰인", "저 그럼 계약하러 GO~~~", ""],
    ],
  },
];

// ---------------------------------------------------------------- deck
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
pres.title = "다음 에피소드 스토리보드";
pres.author = "서울시건축사회 쇼츠";
const C = pres.SchemeColor;
const W = 13.333;

pres.defineSlideMaster({
  title: "TITLE",
  background: { color: THEME.colors.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.7, h: 1.4, fontSize: 44, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 1.2, fontSize: 20, color: C.background2, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SCENE",
  background: { color: THEME.colors.lt1 },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.35, w: 7.4, h: 0.7, fontSize: 30, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.5, y: 1.0, w: 12.3, h: 0.4, fontSize: 14, color: C.accent2, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: THEME.colors.accent2, fontFace: FONT },
});

// 화자 범례 (pill)
function legend(slide, x, y) {
  const items = [["건축사", SPK["건축사"]], ["의뢰인", SPK["의뢰인"]], ["임대전문가", SPK["임대전문가"]], ["지문·연출", SPK["지문"]]];
  let cx = x;
  for (const [label, col] of items) {
    const w = 0.28 + label.length * 0.2;
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y, w, h: 0.32, rectRadius: 0.16, fill: { color: col }, line: { color: col }, objectName: `범례 ${label}` });
    slide.addText(label, { x: cx, y, w, h: 0.32, fontSize: 11, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `범례 텍스트 ${label}` });
    cx += w + 0.12;
  }
}

// ---- 1. 표지
pres.addSection({ title: "표지" });
{
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "표지" });
  s.addText("다음 에피소드 스토리보드", { placeholder: "title" });
  s.addText("서울시건축사회 쇼츠  ·  대사와 지문 (그림 없음)  ·  수정용 초안", { placeholder: "body" });
  s.addText("등장인물", { x: 0.8, y: 5.55, w: 3, h: 0.35, fontSize: 14, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
  legend(s, 0.8, 5.95);
  s.addNotes("원본 기획의 '클라이언트'는 모두 '의뢰인'으로 바꿨습니다.");
}

// ---- 2. 전체 흐름
pres.addSection({ title: "전체 흐름" });
{
  const s = pres.addSlide({ masterName: "SCENE", sectionTitle: "전체 흐름" });
  s.addText("전체 흐름", { placeholder: "title" });
  s.addText("지난 에피소드에서 건물 매입을 포기한 의뢰인이, 이번엔 땅부터 건축사와 함께 신축을 준비합니다", { placeholder: "body" });
  const cw = 2.93, gap = 0.2, y = 1.8, h = 3.6;
  SCENES.forEach((sc, i) => {
    const x = 0.5 + i * (cw + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h, rectRadius: 0.12, fill: { color: THEME.colors.lt2 }, line: { color: THEME.colors.accent5 }, objectName: `씬 카드 ${sc.no}` });
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.7, h: 0.7, fill: { color: THEME.colors.dk2 }, line: { color: THEME.colors.dk2 }, objectName: `씬 번호 원 ${sc.no}` });
    s.addText(String(sc.no), { x: x + 0.3, y: y + 0.3, w: 0.7, h: 0.7, fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(sc.title, { x: x + 0.3, y: y + 1.2, w: cw - 0.6, h: 0.5, fontSize: 18, bold: true, color: THEME.colors.dk1, margin: 0, isTextBox: true });
    s.addText(sc.place, { x: x + 0.3, y: y + 1.75, w: cw - 0.6, h: 0.8, fontSize: 13, color: THEME.colors.accent2, valign: "top", margin: 0, isTextBox: true });
    const who = [...new Set(sc.rows.map(r => r[0]).filter(r => r !== "지문"))].join(" · ");
    s.addText(who, { x: x + 0.3, y: y + h - 0.75, w: cw - 0.6, h: 0.4, fontSize: 12, bold: true, color: THEME.colors.accent4, margin: 0, isTextBox: true });
  });
  s.addText("연락처 이름 변화:  건물 안사신 분  →  곧 땅 사실분", { x: 0.5, y: 6.2, w: 9, h: 0.4, fontSize: 14, italic: true, color: SPK["지문"], margin: 0, isTextBox: true });
  legend(s, 0.5, 6.75);
}

// ---- 3. 씬 슬라이드 (표)
const COLW = [0.55, 1.45, 6.5, 3.83]; // 합 12.33
function sceneSlide(sc, rows, startIdx, part, parts) {
  const s = pres.addSlide({ masterName: "SCENE", sectionTitle: `씬 ${sc.no}` });
  s.addText(`씬 ${sc.no}. ${sc.title}` + (parts > 1 ? ` (${part}/${parts})` : ""), { placeholder: "title" });
  s.addText(sc.place, { placeholder: "body" });
  legend(s, 8.1, 0.55);
  const hdr = ["#", "화자", "대사", "지문 · 연출"].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: THEME.colors.dk2 }, fontSize: 13 } }));
  const body = rows.map((r, i) => {
    const [spk, line, dir] = r;
    const isDir = spk === "지문";
    return [
      { text: `${sc.no}-${startIdx + i + 1}`, options: { color: THEME.colors.accent2, fontSize: 12, align: "center" } },
      { text: isDir ? "지문" : spk, options: { bold: true, color: SPK[spk], fontSize: 14 } },
      { text: line, options: { color: THEME.colors.dk1, fontSize: 14 } },
      { text: dir, options: { color: SPK["지문"], italic: true, fontSize: 13 } },
    ];
  });
  s.addTable([hdr, ...body], {
    x: 0.5, y: 1.6, w: 12.33, colW: COLW,
    fontFace: FONT, valign: "middle", margin: [0.06, 0.1, 0.06, 0.1],
    border: { type: "solid", pt: 0.75, color: THEME.colors.accent5 },
    fill: { color: "FFFFFF" },
    autoPage: false,
  });
  s.addNotes(`씬 ${sc.no} 메모: `);
}

for (const sc of SCENES) {
  pres.addSection({ title: `씬 ${sc.no}` });
  const MAX = 10;
  if (sc.rows.length > MAX + 1) {
    const half = Math.ceil(sc.rows.length / 2);
    sceneSlide(sc, sc.rows.slice(0, half), 0, 1, 2);
    sceneSlide(sc, sc.rows.slice(half), half, 2, 2);
  } else sceneSlide(sc, sc.rows, 0, 1, 1);
}

// ---- 확인 필요
pres.addSection({ title: "확인 필요" });
{
  const s = pres.addSlide({ masterName: "SCENE", sectionTitle: "확인 필요" });
  s.addText("확인이 필요한 부분", { placeholder: "title" });
  s.addText("원본 기획에서 읽기 애매했던 곳입니다. 표에서 바로 고치면 됩니다", { placeholder: "body" });
  const items = [
    ["3-1", "\"롱탕임 노씨\"는 원문대로 두었습니다. '롱타임 노씨(Long time no see)'의 의도된 말장난인지 확인해 주세요."],
    ["4-1~4-3", "씬 4 첫 부분(똑. / 의뢰인 인사 / 하이염.)의 순서는 원본 배치에서 추정했습니다."],
    ["전체", "원본의 '클라이언트'는 모두 '의뢰인'으로 바꿨습니다. '블라블라', '이렇쿵저렇쿵'은 확정 대사가 들어갈 자리로 그대로 두었습니다."],
  ];
  items.forEach(([tag, txt], i) => {
    const y = 1.8 + i * 1.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 12.33, h: 1.2, rectRadius: 0.1, fill: { color: THEME.colors.lt2 }, line: { color: THEME.colors.accent5 }, objectName: `확인 카드 ${i + 1}` });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: y + 0.36, w: 1.3, h: 0.48, rectRadius: 0.24, fill: { color: SPK["지문"] }, line: { color: SPK["지문"] }, objectName: `확인 태그 ${i + 1}` });
    s.addText(tag, { x: 0.8, y: y + 0.36, w: 1.3, h: 0.48, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(txt, { x: 2.4, y: y + 0.1, w: 10.1, h: 1.0, fontSize: 15, color: THEME.colors.dk1, valign: "middle", margin: 0, isTextBox: true });
  });
}

(async () => {
  const out = path.join(__dirname, "storyboard_next_episode.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
