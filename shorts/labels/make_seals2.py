"""Traditional-seal (낙관) style stamps: clean flat red, single thick square border, each syllable
stretched to fill its grid cell like seal script. Reading order: rows, left-to-right, so viewers read it at a glance."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = '/home/user/art-grants-alert/shorts/labels/seals2/'
FONT = '/home/user/art-grants-alert/shorts/fonts/NanumSquareRoundB.ttf'   # rounded stroke ends, like seal script
RED = (226, 28, 36)

def glyph(ch, w, h, weight_px):
    """Render one syllable and stretch it to fill a w x h cell (seal-script feel)."""
    f = ImageFont.truetype(FONT, 400)
    im = Image.new('L', (520, 520), 0); d = ImageDraw.Draw(im)
    d.text((260, 260), ch, font=f, fill=255, anchor='mm')
    im = im.crop(im.getbbox())
    g = im.resize((w, h), Image.LANCZOS)
    return g

def seal(text, name, cols, rows, cell=230, gap=14, border=30, pad=26, paper=False):
    W = cols * cell + (cols - 1) * gap + 2 * (border + pad)
    H = rows * cell + (rows - 1) * gap + 2 * (border + pad)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.rectangle((border / 2, border / 2, W - border / 2, H - border / 2), outline=255, width=border)
    chars = list(text.replace(' ', ''))
    i = 0
    for r in range(rows):                       # read left-to-right, top row first (easy to read in a short)
        for c in range(cols):
            if i >= len(chars): break
            x = border + pad + c * (cell + gap); y = border + pad + r * (cell + gap)
            m.paste(glyph(chars[i], cell, cell, 0), (x, y), glyph(chars[i], cell, cell, 0)); i += 1
    a = np.asarray(m)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = RED; rgba[..., 3] = a
    if paper:   # warm paper fill behind the red so it reads on busy photo backgrounds
        base = np.zeros((H, W, 4), np.uint8); base[..., :3] = (250, 246, 236); base[..., 3] = 255
        al = a[..., None] / 255.0
        base[..., :3] = (base[..., :3] * (1 - al) + np.array(RED) * al).astype(np.uint8)
        rgba = base
    im = Image.fromarray(rgba); im.save(OUT + name + '.png'); return im

items = [seal('틈', 'seal_06_gap', 1, 1),
         seal('누수', 'seal_01_leak', 1, 2),
         seal('균열', 'seal_02_crack', 1, 2),
         seal('벽체손상', 'seal_03_wall', 2, 2),
         seal('기둥없음', 'seal_04_no_column', 2, 2),
         seal('안전비용', 'seal_05_safety_cost', 2, 2)]
for t, n, c, r in [('틈', 'seal_06_gap', 1, 1), ('누수', 'seal_01_leak', 1, 2), ('균열', 'seal_02_crack', 1, 2), ('벽체손상', 'seal_03_wall', 2, 2),
                   ('기둥없음', 'seal_04_no_column', 2, 2), ('안전비용', 'seal_05_safety_cost', 2, 2)]:
    seal(t, n + '_paper', c, r, paper=True)
sheet = Image.new('RGB', (1900, 760), (255, 255, 255)); x = 30
for it in items:
    t = it.copy(); t.thumbnail((240, 480)); sheet.paste(t, (x, (760 - t.height) // 2), t); x += t.width + 40
sheet.save(OUT + 'seals_sheet.jpg', quality=92); print('ok')
