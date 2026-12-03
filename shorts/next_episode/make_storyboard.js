// 다음 에피소드 스토리보드 (그림 없이 대사·지문) — 한 장에 전체가 보이는 편집용 PPTX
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
    accent2: "5F6573", // 의뢰인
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
    no: 3, title: "임대전문가와 점검", place: "며칠 후 · 화상회의 · 수요·면적·임대료",
    rows: [
      ["건축사", "롱타임 노씨", ""],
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

// ---------------------------------------------------------------- deck (한 장)
const pres = new pptxgen();
const W = 20, H = 11.25; // 16:9, 넓은 캔버스 (한 장에 4씬)
pres.defineLayout({ name: "ONEPAGE", width: W, height: H });
pres.layout = "ONEPAGE";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
pres.title = "다음 에피소드 스토리보드";
pres.author = "서울시건축사회 쇼츠";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "ONEPAGE",
  background: { color: THEME.colors.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 11, h: 0.8, fontSize: 34, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.1, w: 13, h: 0.45, fontSize: 16, color: C.accent2, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
});

function legend(slide, x, y) {
  const items = [["건축사", SPK["건축사"]], ["의뢰인", SPK["의뢰인"]], ["임대전문가", SPK["임대전문가"]], ["▸ 지문·연출", SPK["지문"]]];
  let cx = x;
  for (const [label, col] of items) {
    const w = 0.4 + label.length * 0.22;
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y, w, h: 0.4, rectRadius: 0.2, fill: { color: col }, line: { color: col }, objectName: `범례 ${label}` });
    slide.addText(label, { x: cx, y, w, h: 0.4, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    cx += w + 0.15;
  }
}

const s = pres.addSlide({ masterName: "ONEPAGE" });
s.addText("다음 에피소드 스토리보드", { placeholder: "title" });
s.addText("지난 에피소드에서 건물 매입을 포기한 의뢰인이, 이번엔 땅부터 건축사와 함께 신축을 준비합니다", { placeholder: "body" });
legend(s, 13.85, 0.55);

const X0 = 0.6, GAP = 0.25, TOP = 1.95, BOT = H - 0.55;
const CW = (W - 2 * X0 - 3 * GAP) / 4;
SCENES.forEach((sc, i) => {
  const x = X0 + i * (CW + GAP);
  // 카드 배경
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: TOP, w: CW, h: BOT - TOP, rectRadius: 0.12, fill: { color: THEME.colors.lt2 }, line: { color: THEME.colors.accent5 }, objectName: `씬 ${sc.no} 카드` });
  // 머리: 번호 원 + 제목 + 장소
  s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: TOP + 0.25, w: 0.65, h: 0.65, fill: { color: THEME.colors.dk2 }, line: { color: THEME.colors.dk2 }, objectName: `씬 ${sc.no} 번호` });
  s.addText(String(sc.no), { x: x + 0.25, y: TOP + 0.25, w: 0.65, h: 0.65, fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText(sc.title, { x: x + 1.05, y: TOP + 0.2, w: CW - 1.25, h: 0.45, fontSize: 20, bold: true, color: THEME.colors.dk1, valign: "middle", margin: 0, isTextBox: true, objectName: `씬 ${sc.no} 제목` });
  s.addText(sc.place, { x: x + 1.05, y: TOP + 0.65, w: CW - 1.2, h: 0.35, fontSize: 12, color: THEME.colors.accent2, valign: "middle", margin: 0, isTextBox: true, objectName: `씬 ${sc.no} 장소` });

  // 본문: 화자 + 대사 / ▸ 지문 — 텍스트 상자 하나 (편집하기 쉽게)
  const runs = [];
  const P = (arr, extra) => arr.forEach((r, k) => runs.push({ text: r.text, options: Object.assign({}, r.options, k === arr.length - 1 ? { breakLine: true, ...extra } : {}) }));
  sc.rows.forEach(([spk, line, dir]) => {
    if (line) {
      const lines = line.split("\n");
      P([
        { text: spk + "  ", options: { bold: true, color: SPK[spk] } },
        ...lines.map((t, j) => ({ text: t, options: { color: THEME.colors.dk1, ...(j ? { softBreakBefore: true } : {}) } })),
      ], {});
    }
    if (dir) {
      P([{ text: "▸ " + dir.replace(/\n/g, " "), options: { italic: true, color: SPK["지문"] } }], {});
    }
  });
  if (runs.length) delete runs[runs.length - 1].options.breakLine;
  s.addText(runs, {
    x: x + 0.25, y: TOP + 1.2, w: CW - 0.5, h: BOT - TOP - 1.4,
    fontSize: 15, valign: "top", margin: 0, paraSpaceAfter: 9, lineSpacingMultiple: 1.1,
    isTextBox: true, objectName: `씬 ${sc.no} 대사`,
  });
});
s.addNotes("원본 기획의 '클라이언트'는 모두 '의뢰인'으로 바꿨습니다. 연락처 이름 변화: 건물 안사신 분 → 곧 땅 사실분. '블라블라', '이렇쿵저렇쿵'은 확정 대사 자리.");

(async () => {
  const out = path.join(__dirname, "storyboard_next_episode.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
