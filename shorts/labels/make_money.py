"""Cartoon money (flat, thick black outline, stylized — not a copy of real banknotes) + a 'money burst' overlay clip.
Outputs: bill_*.png, coin.png, money_burst.mov (ProRes 4444 with alpha), money_burst_preview.mp4 (over the cafe image)."""
import math, random, subprocess, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = '/home/user/art-grants-alert/shorts/labels/money/'
FONT = '/home/user/art-grants-alert/shorts/fonts/NanumSquareEB.ttf'
BLACK = (25, 25, 25, 255)

def bill(name, fill, dark, w=420, h=200):
    S = 2; im = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(im)
    o = 10 * S
    d.rounded_rectangle((o, o, w * S - o, h * S - o), radius=18 * S, fill=fill, outline=BLACK, width=9 * S)
    d.rounded_rectangle((o + 26 * S, o + 22 * S, w * S - o - 26 * S, h * S - o - 22 * S), radius=10 * S, outline=dark, width=5 * S)
    cx, cy, r = w * S / 2, h * S / 2, 52 * S
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=BLACK, width=7 * S)
    d.text((cx, cy + 4 * S), '₩', font=ImageFont.truetype(FONT, 70 * S), fill=dark, anchor='mm')
    for sx in (0.2, 0.8):
        d.ellipse((w * S * sx - 18 * S, cy - 18 * S, w * S * sx + 18 * S, cy + 18 * S), fill=dark)
    im = im.resize((w, h), Image.LANCZOS); im.save(OUT + name + '.png'); return im

def coin(name='coin', r=70):
    S = 2; im = Image.new('RGBA', (r * 2 * S + 20, r * 2 * S + 20)); d = ImageDraw.Draw(im); c = r * S + 10
    d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), fill=(255, 205, 40, 255), outline=BLACK, width=8 * S)
    d.ellipse((c - r * S * 0.72, c - r * S * 0.72, c + r * S * 0.72, c + r * S * 0.72), outline=(205, 140, 0, 255), width=6 * S)
    d.text((c, c + 4 * S), '₩', font=ImageFont.truetype(FONT, int(r * 1.0 * S)), fill=BLACK, anchor='mm')
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS); im.save(OUT + name + '.png'); return im

bills = [bill('bill_green', (120, 200, 120, 255), (40, 120, 60, 255)),
         bill('bill_yellow', (250, 215, 95, 255), (190, 120, 20, 255)),
         bill('bill_blue', (140, 190, 235, 255), (40, 90, 160, 255))]
cn = coin()

# ---- money burst: 3 s, 24 fps, 1080x1920, items shoot up from a source point, spin, then fall
W, H, FPS, T = 1080, 1920, 24, 3.0
src = (540, 1250)   # roughly where the shop/table is in the thought-cloud cafe
rnd = random.Random(7); parts = []
for i in range(34):
    kind = rnd.random()
    sprite = cn if kind < 0.3 else rnd.choice(bills)
    sc = rnd.uniform(0.45, 0.8) if sprite is not cn else rnd.uniform(0.45, 0.7)
    ang = math.radians(rnd.uniform(-150, -30)); spd = rnd.uniform(1300, 2100)
    parts.append(dict(s=sprite.resize((int(sprite.width * sc), int(sprite.height * sc)), Image.LANCZOS),
                      t0=rnd.uniform(0, 1.2), vx=math.cos(ang) * spd, vy=math.sin(ang) * spd,
                      rot0=rnd.uniform(0, 360), vr=rnd.uniform(-540, 540), flut=rnd.uniform(2, 5)))
tmp = OUT + '_frames/'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
cafe = Image.open('/home/user/art-grants-alert/shorts/bg/D2_remodel_post.jpg').convert('RGB').resize((W, H))
pv = OUT + '_pv/'; shutil.rmtree(pv, ignore_errors=True); os.makedirs(pv)
g = 2600
for f in range(int(T * FPS)):
    t = f / FPS; fr = Image.new('RGBA', (W, H))
    for p in parts:
        dt = t - p['t0']
        if dt < 0: continue
        drag = 1 / (1 + 0.9 * dt)
        x = src[0] + p['vx'] * dt * drag + 40 * math.sin(dt * p['flut'] * 2)
        y = src[1] + p['vy'] * dt * drag + 0.5 * g * dt * dt * 0.55
        if y > H + 200: continue
        sp = p['s'].rotate(p['rot0'] + p['vr'] * dt, expand=True, resample=Image.BICUBIC)
        sx = max(0.2, abs(math.cos(dt * p['flut'])))          # flutter flip
        if p['s'] is not cn: sp = sp.resize((max(1, int(sp.width * sx)), sp.height))
        a = min(1.0, dt / 0.08)
        if a < 1: sp.putalpha(sp.split()[3].point(lambda v: int(v * a)))
        fr.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))
    fr.save(tmp + f'{f:04d}.png')
    c = cafe.convert('RGBA'); c.alpha_composite(fr); c.convert('RGB').save(pv + f'{f:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '%04d.png', '-c:v', 'prores_ks', '-profile:v', '4444',
                '-pix_fmt', 'yuva444p10le', OUT + 'money_burst.mov'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', pv + '%04d.jpg', '-c:v', 'libx264', '-crf', '20',
                '-pix_fmt', 'yuv420p', OUT + 'money_burst_preview.mp4'], check=True)
shutil.rmtree(tmp); shutil.rmtree(pv)
sheet = Image.new('RGBA', (1400, 300), (200, 200, 200, 255)); x = 20
for it in bills + [cn]:
    sheet.alpha_composite(it, (x, (300 - it.height) // 2)); x += it.width + 30
sheet.convert('RGB').save(OUT + 'money_sheet.jpg', quality=90); print('ok')
