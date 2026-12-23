# Animate the existing blueprint pixel insert (14px cells) as an 8fps GIF-style loop
import numpy as np, os, sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
B=np.array(Image.open(f'{D}/../ae_assets/arch_plan_face.png').convert('RGB'))
P=14; O=4
def px(c): return O+c*P
def move(img,r0,r1,c0,c1,dy,dx,fill=(0,0,0)):
    y0,y1,x0,x1=px(r0),px(r1+1),px(c0),px(c1+1)
    reg=img[y0:y1,x0:x1].copy(); img[y0:y1,x0:x1]=fill
    ty,tx=y0+dy*P,x0+dx*P
    tgt=img[ty:ty+reg.shape[0],tx:tx+reg.shape[1]]
    m=(reg.sum(2)>40)[...,None]
    img[ty:ty+reg.shape[0],tx:tx+reg.shape[1]]=np.where(m,reg,tgt)
    return img
YEL=(253,202,1)
DOC=(7,15,22,26); COIN=(7,15,31,36); BULB=(6,15,40,46)
def icon_up(img,ic,n=1): r0,r1,c0,c1=ic; return move(img,r0,r1,c0,c1,-n,0)
def body_up(img): return move(img,16,60,8,59,-1,0)
def paper_up(img,n=1):
    # vacated area: body yellow only where the body actually is (cols 40-42), black outside it
    y0,y1=px(38),px(60); keep=img[y0:y1,px(40):px(43)].copy()
    move(img,38,59,40,58,-n,0,fill=(0,0,0))
    if n==0: return img
    reg=img[y0:y1,px(40):px(43)]; vac=(reg.sum(2)<=40)
    reg[vac]=np.array(YEL,dtype=reg.dtype)
    return img
def rays(img,cx,cy):
    for dx,dy in [(-4,0),(4,0),(-3,-3),(3,-3),(0,-4)]:
        x,y=px(cx+dx),px(cy+dy); img[y:y+P,x:x+P]=(255,255,255)
    return img
frames=[]
seq=[('doc',0),('coin',1),('bulb',0),('doc',1),('coin',0),('bulb',1)]
for ic,bu in seq:
    f=B.copy()
    if bu: body_up(f); paper_up(f,0)
    icon_up(f,{'doc':DOC,'coin':COIN,'bulb':BULB}[ic],2 if not bu else 3)
    if not bu: paper_up(f,1)
    frames.append(f)
for n in range(6):   # finale: paper raised high + bulb flashing with rays
    f=B.copy(); paper_up(f,2); icon_up(f,BULB,2)
    if n%2==0: rays(f,43,9)
    frames.append(f)
out=[Image.fromarray(f) for f in frames]
os.makedirs(f'{D}/plan_frames',exist_ok=True)
for i,im in enumerate(out): im.save(f'{D}/plan_frames/plan_{i:02d}.png')
out[0].resize((480,480),Image.NEAREST).save(f'{D}/arch_plan_anim.gif',save_all=True,append_images=[o.resize((480,480),Image.NEAREST) for o in out[1:]],duration=120,loop=0)
print(len(out))
