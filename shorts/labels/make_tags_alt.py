"""Alternative 'problem tag' styles matching the flat cartoon look (thick black outlines, bold type)."""
from PIL import Image, ImageDraw, ImageFont
OUT = '/home/user/art-grants-alert/shorts/labels/stamps_alt/'
FONT = '/home/user/art-grants-alert/shorts/fonts/NanumSquareEB.ttf'
BLACK = (25, 25, 25, 255); WHITE = (255, 255, 255, 255); RED = (230, 45, 45, 255); YEL = (255, 205, 0, 255)

def fnt(s): return ImageFont.truetype(FONT, s)

def sticker(text, name, size=120, fg=RED, angle=-6):
    """A: speech-bubble-style sticker: white rounded box, thick black outline, bold red text, hard drop shadow."""
    f = fnt(size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
    W, H = int(tw + size * 1.0), int(size * 1.6); pad = 30
    im = Image.new('RGBA', (W + pad * 2, H + pad * 2)); d = ImageDraw.Draw(im)
    r = H // 3; o = 14
    d.rounded_rectangle((pad + o, pad + o, pad + W + o, pad + H + o), radius=r, fill=BLACK)          # hard shadow
    d.rounded_rectangle((pad, pad, pad + W, pad + H), radius=r, fill=WHITE, outline=BLACK, width=10)
    d.text((pad + W / 2, pad + H / 2 + 4), text, font=f, fill=fg, anchor='mm')
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True); im = im.crop(im.getbbox()); im.save(OUT + name + '.png'); return im

def pop(text, name, size=170, fill=YEL, angle=-5):
    """B: caption-style pop text (like the '엉?? 헐!!?' captions): bold fill + thick black stroke + offset shadow."""
    f = fnt(size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
    W, H = int(tw + 80), int(size * 1.5)
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.text((W / 2 + 10, H / 2 + 12), text, font=f, fill=BLACK, anchor='mm', stroke_width=16, stroke_fill=BLACK)
    d.text((W / 2, H / 2), text, font=f, fill=fill, anchor='mm', stroke_width=16, stroke_fill=BLACK)
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True); im = im.crop(im.getbbox()); im.save(OUT + name + '.png'); return im

def tape(text, name, size=110, angle=-7, W=1200):
    """C: hazard tape strip: yellow/black stripes with a yellow label in the middle."""
    H = int(size * 1.7); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=YEL)
    st = 70
    for x in range(-H, W + H, st * 2):
        d.polygon([(x, 0), (x + st, 0), (x + st - H, H), (x - H, H)], fill=BLACK)
    f = fnt(size); tw = d.textlength(text, font=f); bw = tw + size * 0.9
    d.rectangle(((W - bw) / 2, 10, (W + bw) / 2, H - 10), fill=YEL)
    d.text((W / 2, H / 2 + 4), text, font=f, fill=BLACK, anchor='mm')
    d.rectangle((0, 0, W - 1, H - 1), outline=BLACK, width=8)
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True); im = im.crop(im.getbbox()); im.save(OUT + name + '.png'); return im

A = [sticker('누수', 'A_sticker_leak'), sticker('기둥 없음!', 'A_sticker_no_column', size=140)]
B = [pop('누수!', 'B_pop_leak', size=150, fill=WHITE), pop('기둥 없음!!', 'B_pop_no_column', size=190, fill=YEL)]
C = [tape('누수', 'C_tape_leak', W=700), tape('기둥 없음', 'C_tape_no_column', size=130, W=1150)]
bg = Image.open('/home/user/art-grants-alert/shorts/bg/inspect/insp1_ceiling.jpg').convert('RGB').resize((1080, 1920))
sheet = Image.new('RGB', (3 * 560 + 40, 1000), (255, 255, 255))
for i, (lab, items) in enumerate([('A 스티커형', A), ('B 자막 팝업형', B), ('C 경고 테이프형', C)]):
    panel = bg.crop((0, 300, 1080, 2200 - 300)).resize((540, 800)).convert('RGBA')
    y = 120
    for it in items:
        t = it.copy(); t.thumbnail((500, 260)); panel.alpha_composite(t, ((540 - t.width) // 2, y)); y += t.height + 120
    sheet.paste(panel.convert('RGB'), (20 + i * 560, 120))
    ImageDraw.Draw(sheet).text((20 + i * 560 + 270, 60), lab, font=fnt(44), fill=(20, 20, 20), anchor='mm')
sheet.save(OUT + 'alt_styles_sheet.jpg', quality=90); print('ok')
