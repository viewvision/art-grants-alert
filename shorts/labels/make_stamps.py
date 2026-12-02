"""Red rubber-stamp PNGs (transparent) + roof-weight arrows for the v4 inspection scenes."""
import numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = '/home/user/art-grants-alert/shorts/labels/stamps/'
FONT = '/home/user/art-grants-alert/shorts/fonts/NanumSquareEB.ttf'
RED = (222, 40, 40)

def grunge(alpha, seed, amount=0.22):
    rng = np.random.default_rng(seed)
    h, w = alpha.shape
    n = rng.random((h // 6 + 1, w // 6 + 1))
    n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.0
    speck = rng.random((h, w)) > 0.985
    a = alpha * (1 - amount * (n > 0.72)) * (1 - 0.85 * speck)
    return a

def stamp(text, name, size=150, sub=None, color=RED, angle=-8, seed=0, warn=False):
    f = ImageFont.truetype(FONT, size)
    tmp = ImageDraw.Draw(Image.new('L', (10, 10)))
    tw = tmp.textlength(text, font=f); pad = int(size * 0.45)
    sub_f = ImageFont.truetype(FONT, int(size * 0.32)) if sub else None
    sub_h = int(size * 0.45) if sub else 0
    icon_w = int(size * 1.05) if warn else 0
    W, H = int(tw + pad * 2 + icon_w), int(size * 1.55 + sub_h)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    bw = max(8, size // 12)
    d.rounded_rectangle((bw, bw, W - bw, H - bw), radius=size // 5, outline=255, width=bw)
    d.rounded_rectangle((bw * 3, bw * 3, W - bw * 3, H - bw * 3), radius=size // 7, outline=255, width=max(3, bw // 3))
    x0 = pad + icon_w
    if warn:   # warning triangle
        cx, cy, r = pad + icon_w * 0.42, H / 2 - sub_h / 2, size * 0.55
        d.polygon([(cx, cy - r), (cx + r * 0.95, cy + r * 0.75), (cx - r * 0.95, cy + r * 0.75)], fill=255)
        bwid = r * 0.16   # exclamation mark cut out of the triangle
        d.rounded_rectangle((cx - bwid / 2, cy - r * 0.42, cx + bwid / 2, cy + r * 0.28), radius=bwid / 2, fill=0)
        d.ellipse((cx - bwid * 0.65, cy + r * 0.42, cx + bwid * 0.65, cy + r * 0.42 + bwid * 1.3), fill=0)
    d.text((x0, (H - sub_h) / 2), text, font=f, fill=255, anchor='lm')
    if sub: d.text((W / 2, H - bw * 3 - sub_h * 0.55), sub, font=sub_f, fill=255, anchor='mm')
    a = grunge(np.asarray(m) / 255.0, seed)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = color; rgba[..., 3] = (a * 255).astype(np.uint8)
    im = Image.fromarray(rgba).rotate(angle, resample=Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox()); im.save(OUT + name + '.png'); return im

def arrows(name, n=3, w=900, h=520, color=RED):
    """Three bold hand-drawn-ish down arrows for 'roof weight pressing down'."""
    S = 3; im = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    for i in range(n):
        cx = (i + 0.5) * w / n * S; top = 30 * S + rnd.uniform(-10, 10) * S; bot = h * S - 30 * S
        shaft = 80 * S; head = 170 * S; hh = 150 * S
        wob = lambda v: v + rnd.uniform(-5, 5) * S
        d.polygon([(wob(cx - shaft / 2), top), (wob(cx + shaft / 2), top), (wob(cx + shaft / 2), bot - hh),
                   (wob(cx + head / 2), bot - hh), (cx, bot), (wob(cx - head / 2), bot - hh), (wob(cx - shaft / 2), bot - hh)],
                  fill=color + (255,), outline=(20, 20, 20, 255), width=7 * S)
    im = im.resize((w, h), Image.LANCZOS); im.save(OUT + name + '.png'); return im

items = [stamp('누수', 'stamp_01_leak', seed=1, angle=-9),
         stamp('균열', 'stamp_02_crack', seed=2, angle=7),
         stamp('벽체 손상', 'stamp_03_wall', seed=3, angle=-6),
         stamp('기둥 없음', 'stamp_04_no_column', size=190, seed=4, angle=-5, warn=True),
         stamp('안전과 비용', 'stamp_05_safety_cost', size=150, seed=5, angle=-4, sub='매입 전 현장조사가 지켜준 것')]
arrows('arrows_roof_weight')
# also a label version: arrows + text
ar = Image.open(OUT + 'arrows_roof_weight.png'); W2 = ar.width; lab = Image.new('RGBA', (W2, ar.height + 170)); lab.alpha_composite(ar, (0, 170))
d = ImageDraw.Draw(lab); f = ImageFont.truetype(FONT, 120)
d.text((W2 / 2, 80), '지붕 무게', font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=12, stroke_fill=(20, 20, 20, 255))
lab.save(OUT + 'arrows_roof_weight_label.png')
# contact sheet on a mid-grey photo-like bg
sheet = Image.new('RGB', (1500, 1400), (120, 118, 112)); x, y = 30, 30
for im in items + [lab]:
    t = im.copy(); t.thumbnail((700, 420))
    if x + t.width > 1480: x, y = 30, y + 440
    sheet.paste(t, (x, y), t); x += t.width + 40
sheet.save(OUT + 'stamps_sheet.jpg', quality=90)
print('ok')
