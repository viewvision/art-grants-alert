# 서류 캐릭터 + 영문 키네틱 텍스트: CHECK!가 박자마다 아래에서 들어오고 앞 단어들은 한 칸씩 위로 밀려 올라감 (레퍼런스식 흰 사선 와이프)
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
FD, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
S=600; BEAT=5; COL=[(236,32,72),(247,150,30),(30,170,90),(40,110,230)]
F=ImageFont.truetype(f'{FD}/Pretendard-Black.otf',96)
a=np.array(Image.open(SRC).convert('RGB')); w=a.min(2)>238
lab,_=ndimage.label(w); e=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]); e.discard(0)
al=np.where(np.isin(lab,list(e)),0,255).astype(np.uint8)
ch=Image.fromarray(np.dstack([a,al])); ch=ch.crop(ch.getbbox()); ch.thumbnail((330,330),Image.LANCZOS)
y=np.linspace(0,1,S)[:,None,None]; BG=Image.fromarray((np.array([20,214,205])*(1-y)+np.array([150,245,225])*y).repeat(S,1).astype(np.uint8),'RGB')
WORD={}
for c in COL:
    im=Image.new('RGBA',(420,120),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((210,60),'CHECK!',font=F,fill=c,anchor='mm')
    WORD[c]=im.transform(im.size,Image.AFFINE,(1,0.22,-14,0,1,0),Image.BICUBIC)
ease=lambda t:1-(1-min(max(t,0),1))**3
ROW=82; Y0=255          # newest row centre; older rows go up by ROW
frames=[]
for f in range(4*BEAT):
    k,p=divmod(f,BEAT); im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    lift=ROW*(1-ease(p/2))                      # stack still sliding up into place
    off=(1-ease(p/2))*S*1.2                     # new word + white band wipe in from right
    # white diagonal band behind the newest row
    by=Y0+lift*0
    d.polygon([(70+off,by-48),(S+150+off,by-48),(S+110+off,by+48),(30+off,by+48)],fill='white')
    for r in range(4):                          # r=0 newest
        col=COL[(k-r)%4]; cy=Y0-r*ROW+(lift if r>0 else 0)
        x=S/2-210+(off if r==0 else 0)
        if cy<-60: continue
        im.alpha_composite(WORD[col],(int(x),int(cy-60))) if x+420<=S+420 and cy-60>=0 else im.paste(WORD[col],(int(x),int(cy-60)),WORD[col])
    hop=[0,-26,-14,-4,0][p]; sq=[0.93,1.04,1.02,1.0,1.0][p]
    c2=ch.resize((int(ch.width*(2-sq)),int(ch.height*sq)),Image.LANCZOS)
    im.alpha_composite(c2,(int(S/2-c2.width/2),int(S-10-c2.height+hop)))
    frames.append(im.convert('RGB'))
frames[0].save(OUT+'.gif',save_all=True,append_images=frames[1:],duration=45,loop=0)
frames[4].save(OUT+'_still.png')
import os; os.makedirs(OUT+'_frames',exist_ok=True)
for i,fr in enumerate(frames): fr.save(f'{OUT}_frames/{i:02d}.png')
print(len(frames))
