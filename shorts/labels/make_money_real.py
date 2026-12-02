"""Money burst with photo-real banknote cutouts (labels/money_real/note_*.png).
usage: make_money_real.py <preview_bg.jpg>
out: money_real/money_burst_real.mov (ProRes 4444 alpha) + money_burst_real_preview.mp4"""
import math, random, subprocess, os, shutil, glob, sys
from PIL import Image, ImageFilter
D = '/home/user/art-grants-alert/shorts/labels/money_real/'
notes = [Image.open(f).convert('RGBA') for f in sorted(glob.glob(D + 'note_*.png'))]
W, H, FPS, T = 1080, 1920, 24, 3.0
src = (540, 1250); rnd = random.Random(11); parts = []
for i in range(40):
    s = rnd.choice(notes); target = rnd.uniform(190, 300)
    sc = target / max(s.width, s.height)
    sp = s.resize((int(s.width * sc), int(s.height * sc)), Image.LANCZOS)
    ang = math.radians(rnd.uniform(-155, -25)); spd = rnd.uniform(1300, 2200)
    parts.append(dict(s=sp, t0=rnd.uniform(0, 1.3), vx=math.cos(ang) * spd, vy=math.sin(ang) * spd,
                      rot0=rnd.uniform(0, 360), vr=rnd.uniform(-420, 420), flut=rnd.uniform(2, 5)))
tmp, pv = D + '_f/', D + '_p/'
for p in (tmp, pv): shutil.rmtree(p, ignore_errors=True); os.makedirs(p)
bg = Image.open(sys.argv[1]).convert('RGB'); s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s))); bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
g = 2400
for f in range(int(T * FPS)):
    t = f / FPS; fr = Image.new('RGBA', (W, H))
    for p in parts:
        dt = t - p['t0']
        if dt < 0: continue
        drag = 1 / (1 + 0.9 * dt)
        x = src[0] + p['vx'] * dt * drag + 50 * math.sin(dt * p['flut'] * 2)
        y = src[1] + p['vy'] * dt * drag + 0.5 * g * dt * dt * 0.55
        if y > H + 300: continue
        sx = max(0.15, abs(math.cos(dt * p['flut'])))                  # paper flutter (flip)
        sp = p['s'].resize((p['s'].width, max(1, int(p['s'].height * sx))))
        sp = sp.rotate(p['rot0'] + p['vr'] * dt, expand=True, resample=Image.BICUBIC)
        speed = math.hypot(p['vx'] * drag, p['vy'] * drag + g * 0.55 * dt)
        if speed > 1500 and dt < 0.4: sp = sp.filter(ImageFilter.GaussianBlur(1.5))   # motion softness at launch
        a = min(1.0, dt / 0.08)
        if a < 1: sp.putalpha(sp.split()[3].point(lambda v: int(v * a)))
        fr.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))
    fr.save(tmp + f'{f:04d}.png'); c = bg.convert('RGBA'); c.alpha_composite(fr); c.convert('RGB').save(pv + f'{f:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp + '%04d.png', '-c:v', 'prores_ks', '-profile:v', '4444',
                '-pix_fmt', 'yuva444p10le', D + 'money_burst_real.mov'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', pv + '%04d.jpg', '-c:v', 'libx264', '-crf', '20',
                '-pix_fmt', 'yuv420p', D + 'money_burst_real_preview.mp4'], check=True)
shutil.rmtree(tmp); shutil.rmtree(pv); print('ok')
