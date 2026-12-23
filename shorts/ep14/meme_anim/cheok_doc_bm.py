# 병맛 버전: 박자마다 배경색 번쩍, 화면 펀치 줌, 단어마다 제멋대로 기울기+검은 외곽선, 캐릭터 발광 떨림
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
FD, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(3)
S=600; BEAT=5; COL=[(236,32,72),(255,170,20),(30,190,90),(40,110,240)]
BGC=[(20,214,205),(255,105,180),(255,222,40),(140,90,255)]
F=ImageFont.truetype(f'{FD}/Pretendard-Black.otf',100)
a=np.array(Image.open(SRC).convert('RGB')); w=a.min(2)>170
lab,_=ndimage.label(w); e=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]); e.discard(0)
bgm=ndimage.binary_dilation(np.isin(lab,list(e)),iterations=2)&(a.min(2)>120)
al=np.where(bgm,0,255).astype(np.uint8)
ch=Image.fromarray(np.dstack([a,al])); ch=ch.crop(ch.getbbox()); ch.thumbnail((330,330),Image.LANCZOS)
TILT=[-9,7,-5,10]; DX=[-30,25,-10,35]
WORD={}
for i,c in enumerate(COL):
    im=Image.new('RGBA',(480,150),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((240,75),'CHECK!',font=F,fill=c,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
    im=im.transform(im.size,Image.AFFINE,(1,0.25,-18,0,1,0),Image.BICUBIC)
    WORD[i]=im.rotate(TILT[i],expand=True,resample=Image.BICUBIC)
ease=lambda t:1-(1-min(max(t,0),1))**3
ROW=86; Y0=255; frames=[]
for f in range(4*BEAT):
    k,p=divmod(f,BEAT)
    bg=BGC[k]; im=Image.new('RGBA',(S,S),bg+(255,)); d=ImageDraw.Draw(im)
    # radial burst lines on the beat
    if p<3:
        for t in range(18):
            ang=t*20+k*7; r0,r1=150,620
            cx,cy=S/2,S-170
            d.polygon([(cx+r0*math.cos(math.radians(ang-3)),cy+r0*math.sin(math.radians(ang-3))),(cx+r1*math.cos(math.radians(ang-3)),cy+r1*math.sin(math.radians(ang-3))),(cx+r1*math.cos(math.radians(ang+3)),cy+r1*math.sin(math.radians(ang+3)))],fill=(255,255,255,110))
    lift=ROW*(1-ease(p/2)); off=(1-ease(p/2))*S*1.2
    d.polygon([(70+off,Y0-52),(S+150+off,Y0-52),(S+110+off,Y0+52),(30+off,Y0+52)],fill='white')
    for r in range(4):
        idx=(k-r)%4; wd=WORD[idx]; cy=Y0-r*ROW+(lift if r>0 else 0)
        sc=1.5-0.5*ease(p/1.5) if r==0 else 1.0
        if sc!=1: wd=wd.resize((int(wd.width*sc),int(wd.height*sc)),Image.LANCZOS)
        x=S/2-wd.width/2+DX[idx]+(off if r==0 else 0)
        im.paste(wd,(int(x),int(cy-wd.height/2)),wd)
    # frantic character: jitter + rotate every frame, big squash on beat
    jx=random.choice([-9,-5,5,9]); rot=random.choice([-7,-4,4,7])
    sq=[0.82,1.12,1.04,1.0,0.97][p]; hop=[0,-40,-18,-6,0][p]
    c2=ch.resize((int(ch.width*(2-sq)),int(ch.height*sq)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
    im.alpha_composite(c2,(int(S/2-c2.width/2+jx),int(S-5-c2.height+hop)))
    out=im.convert('RGB')
    if p==1:  # punch zoom
        z=1.09; zz=out.resize((int(S*z),int(S*z)),Image.LANCZOS); o=(zz.width-S)//2; out=zz.crop((o,o,o+S,o+S))
    frames.append(out)
frames[0].save(OUT+'.gif',save_all=True,append_images=frames[1:],duration=45,loop=0)
frames[3].save(OUT+'_still.png')
import os; os.makedirs(OUT+'_frames',exist_ok=True)
for i,fr in enumerate(frames): fr.save(f'{OUT}_frames/{i:02d}.png')
print(len(frames))
