# "척!척!척!척!" kinetic text loop (fast), style ref: diagonal white wipe + bold italic words
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
FD=sys.argv[1]; OUT=sys.argv[2]
S=600; N=22
F=ImageFont.truetype(f'{FD}/Pretendard-Black.otf',168)
COL=[(236,32,72),(247,150,30),(30,170,90),(40,110,230)]
def grad():
    y=np.linspace(0,1,S)[:,None]; x=np.linspace(0,1,S)[None,:]
    t=(y*0.7+x*0.3)[...,None]
    a=np.array([20,214,205])*(1-t)+np.array([150,245,225])*t
    return Image.fromarray(a.astype(np.uint8),'RGB')
BG=grad()
def word(c,scale):
    im=Image.new('RGBA',(300,260),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((150,130),'척!',font=F,fill=c,anchor='mm')
    im=im.transform(im.size,Image.AFFINE,(1,0.22,-28,0,1,0),Image.BICUBIC)  # italic
    w=max(1,int(300*scale)); h=max(1,int(260*scale)); return im.resize((w,h),Image.LANCZOS)
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
POS=[(172,178),(428,178),(172,422),(428,422)]
frames=[]
for f in range(N):
    im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # white diagonal band: in 0-3, out 18-21
    if f<=3: off=(1-ease(f/3))*S*1.6
    elif f>=18: off=-ease((f-18)/3)*S*1.6
    else: off=0
    band=[(80+off,-20),(S+200+off,-20),(S-80+off,S+20),(-200+off,S+20)]
    d.polygon(band,fill='white')
    shake=(3 if f%2 else -3) if 14<=f<18 else 0
    for k,(cx,cy) in enumerate(POS):
        st=3+k*3
        if f<st: continue
        p=(f-st)/2.0; sc=1.45-0.45*ease(p) if p<1 else 1.0
        if f>=18: sc=1.0
        w=word(COL[k],sc); x=int(cx-w.width/2+off+shake); y=int(cy-w.height/2)
        im.alpha_composite(w,(x,y)) if 0<=x and x+w.width<=S and y>=0 and y+w.height<=S else im.paste(w,(x,y),w)
    frames.append(im.convert('RGB'))
frames[0].save(OUT+'.gif',save_all=True,append_images=frames[1:],duration=40,loop=0)
frames[16].save(OUT+'_still.png')
import os; os.makedirs(OUT+'_frames',exist_ok=True)
for i,fr in enumerate(frames): fr.save(f'{OUT}_frames/{i:02d}.png')
print(len(frames))
