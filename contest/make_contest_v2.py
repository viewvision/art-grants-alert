"""2026 숏폼 영상 공모전 수상작 — 시작/엔딩 화면 (9:16, 1080x1920), 포스터 원본 폰트(SUIT) 적용.

출력 (contest/v2/):
  start_overlay_base.png   시작 화면 오버레이 (투명). 수상명·작품명·제작자는 비워 둠 → AE 텍스트
  ending_base.png          엔딩 화면 배경. 수상명·작품명·제작자는 비워 둠 → AE 텍스트
  layout.json              AE 텍스트 위치/크기/색 (AE 스크립트가 읽음)
  preview_start.jpg / preview_ending.jpg   예시 텍스트를 넣은 확인용 미리보기
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "v2"); os.makedirs(OUT, exist_ok=True)
F = {w: os.path.join(FD, f"SUIT-{w}.ttf") for w in
     ("Thin", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Heavy")}
NAVY = (50, 72, 164)
PAPER = (226, 225, 224)
WHITE = (255, 255, 255)
RED = (225, 40, 40)
W, H = 1080, 1920
CONTEST = "2026 숏폼 영상 공모전"
SLOGAN = "건축엔 건축사가 있습니다"
HOST = "주관 | 서울특별시건축사회 홍보위원회"
LINKS = "www.sira.or.kr   ·   Instagram @kira_seoul"
SAMPLE = {"award": "대상", "title": "건축사의 진심:\nInside the building", "maker": "구앤건 (구재영, 고건)"}

def font(w, s): return ImageFont.truetype(F[w], s)

def paper():
    """포스터와 같은 구겨진 종이 질감 (포스터에 들어 있던 텍스처를 세로로 돌려 사용)."""
    tex = Image.open(os.path.join(HERE, "assets", "paper_texture.png")).convert("L").rotate(90, expand=True)
    tex = tex.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    t = np.asarray(tex).astype(np.float32) / 255.0
    t = 1 - (1 - t) * 0.55                       # 주름 강도
    base = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
    return Image.fromarray(np.clip(base * t[..., None] * 1.02, 0, 255).astype(np.uint8))

def cross(d, x, y, s, col, w=2):
    d.line([(x - s, y), (x + s, y)], fill=col, width=w); d.line([(x, y - s), (x, y + s)], fill=col, width=w)

def corners(d, m, s, col, w=2):
    for x, y in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)): cross(d, x, y, s, col, w)

def logo(im, x, y, h, kind):
    lg = Image.open(os.path.join(HERE, "assets", f"logo_{kind}.png"))
    lg = lg.resize((round(lg.width * h / lg.height), h), Image.LANCZOS)
    im.alpha_composite(lg, (x, y))

# ---------------------------------------------------------------- layout (AE 텍스트도 이 값 사용)
L = {
  "start": {
    "panel": [70, 230, W - 70, 670],
    "badge": [110, 270, 110 + 120, 270 + 64],
    "award": {"x": 170, "y": 316, "size": 40, "font": "SUIT-ExtraBold", "color": NAVY, "just": "center"},
    "title": {"x": 110, "y": 370, "w": W - 220, "h": 200, "size": 64, "lead": 80, "font": "SUIT-Bold", "color": WHITE},
    "maker": {"x": 110, "y": 615, "size": 34, "font": "SUIT-Medium", "color": WHITE},
  },
  "ending": {
    "badge": [110, 520, 110 + 150, 520 + 80],
    "award": {"x": 185, "y": 576, "size": 50, "font": "SUIT-ExtraBold", "color": WHITE, "just": "center"},
    "title": {"x": 110, "y": 660, "w": W - 220, "h": 300, "size": 84, "lead": 108, "font": "SUIT-Bold", "color": NAVY},
    "maker": {"x": 230, "y": 1050, "size": 38, "font": "SUIT-Bold", "color": NAVY},
  },
}

def start_base():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    corners(d, 70, 26, WHITE + (235,), 3)
    d.text((110, 110), "SHORT FORM\nVIDEO CONTEST", font=font("Bold", 24), fill=WHITE, spacing=6)
    d.ellipse((W - 128, 116, W - 112, 132), fill=RED + (255,))
    d.text((W - 140, 111), "REC", font=font("Bold", 26), fill=WHITE, anchor="ra")
    p = L["start"]["panel"]
    pnl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pnl).rectangle(p, fill=NAVY + (235,))
    im = Image.alpha_composite(im, pnl); d = ImageDraw.Draw(im)
    d.rectangle(L["start"]["badge"], fill=WHITE)
    b = L["start"]["badge"]
    d.text((b[2] + 22, (b[1] + b[3]) // 2), CONTEST, font=font("Bold", 34), fill=WHITE, anchor="lm")
    for x in (p[0] + 18, p[2] - 18):                           # 패널 뷰파인더 모서리
        sx = 1 if x < W // 2 else -1
        d.line([(x, p[1] + 18), (x + 26 * sx, p[1] + 18)], fill=WHITE, width=2)
        d.line([(x, p[1] + 18), (x, p[1] + 44)], fill=WHITE, width=2)
        d.line([(x, p[3] - 18), (x + 26 * sx, p[3] - 18)], fill=WHITE, width=2)
        d.line([(x, p[3] - 18), (x, p[3] - 44)], fill=WHITE, width=2)
    logo(im, 110, H - 190, 46, "white")
    return im

def ending_base():
    im = paper().convert("RGBA"); d = ImageDraw.Draw(im)
    corners(d, 70, 26, NAVY)
    d.text((110, 110), "SHORT FORM\nVIDEO CONTEST", font=font("Bold", 24), fill=NAVY, spacing=6)
    d.text((W - 110, 110), "ARCHITECTURE\n& ARCHITECT", font=font("Bold", 24), fill=NAVY, spacing=6, anchor="ra", align="right")
    d.ellipse((W - 128, 206, W - 112, 222), fill=RED); d.text((W - 140, 201), "REC", font=font("Bold", 24), fill=NAVY, anchor="ra")
    b = L["ending"]["badge"]
    d.rectangle(b, fill=NAVY)
    d.text((b[2] + 26, (b[1] + b[3]) // 2), CONTEST, font=font("Bold", 40), fill=NAVY, anchor="lm")
    d.line([(110, 1000), (W - 110, 1000)], fill=NAVY, width=2)
    d.text((110, 1050), "제작", font=font("Regular", 36), fill=NAVY, anchor="ls")
    sy = 1330
    d.rectangle((110, sy, W - 110, sy + 180), fill=NAVY)
    d.text((W // 2, sy + 90), SLOGAN, font=font("Bold", 62), fill=WHITE, anchor="mm")
    d.text((110, 1620), HOST, font=font("Regular", 30), fill=NAVY)
    d.text((110, 1668), LINKS, font=font("Regular", 28), fill=NAVY)
    logo(im, 110, 1745, 52, "navy")
    return im

def put_text(im, spec, text):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(FD, spec["font"] + ".ttf"), spec["size"])
    if spec.get("just") == "center":
        d.text((spec["x"], spec["y"]), text, font=f, fill=tuple(spec["color"]), anchor="ms"); return
    y = spec["y"]
    for line in text.split("\n"):
        d.text((spec["x"], y), line, font=f, fill=tuple(spec["color"]), anchor="ls"); y += spec.get("lead", spec["size"])

def preview(base, which, bg=None):
    im = base.copy()
    if bg is not None:
        frame = bg.convert("RGBA"); frame.alpha_composite(im); im = frame
    s = L[which]
    put_text(im, s["award"], SAMPLE["award"])
    put_text(im, dict(s["title"], y=s["title"]["y"] + s["title"]["size"]), SAMPLE["title"])
    put_text(im, s["maker"], SAMPLE["maker"])
    return im.convert("RGB")

if __name__ == "__main__":
    sb, eb = start_base(), ending_base()
    sb.save(os.path.join(OUT, "start_overlay_base.png")); eb.save(os.path.join(OUT, "ending_base.png"))
    with open(os.path.join(OUT, "layout.json"), "w") as f: json.dump(L, f, ensure_ascii=False, indent=1)
    import sys
    bgp = sys.argv[1] if len(sys.argv) > 1 else None
    bg = None
    if bgp:
        b = Image.open(bgp).convert("RGB"); sc = max(W / b.width, H / b.height)
        b = b.resize((round(b.width * sc), round(b.height * sc)), Image.LANCZOS)
        bg = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H))
    preview(sb, "start", bg).save(os.path.join(OUT, "preview_start.jpg"), quality=92)
    preview(eb, "ending").save(os.path.join(OUT, "preview_ending.jpg"), quality=92)
    print("ok")
