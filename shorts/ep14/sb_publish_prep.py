# rebuild storyboard artifact assets (jpg frames, frame list, A4 PDF) from sb_out
import json,sys,shutil
from PIL import Image, ImageDraw, ImageFont
D,FD=sys.argv[1],sys.argv[2]
fr=json.load(open('sb_out/frames.json'))
for f in fr: Image.open('sb_out/'+f['file']).convert('RGB').resize((540,960),Image.LANCZOS).save(f"{D}/f/{f['n']:02d}.jpg",quality=85)
arr=[{'n':f['n'],'s':f['scene'],'d':f['desc'],'i':f"f/{f['n']:02d}.jpg"} for f in fr]
s=open(D+'/index.html').read(); i=s.find('const F=[')+len('const F='); dep=0
for j in range(i,len(s)):
    if s[j]=='[': dep+=1
    elif s[j]==']':
        dep-=1
        if dep==0: break
s=s[:i]+json.dumps(arr,ensure_ascii=False)+s[j+1:]
import re; s=re.sub(r'\d+컷 구성입니다',f'{len(fr)}컷 구성입니다',s)
open(D+'/index.html','w').write(s)
PW,PH=1240,1754; fb=ImageFont.truetype(FD+'/Pretendard-Bold.otf',26); fr_=ImageFont.truetype(FD+'/Pretendard-Regular.otf',19)
def wrap(d,t,f,w):
    out=[];cur=''
    for ch in t:
        if d.textlength(cur+ch,font=f)>w and cur: out.append(cur);cur=ch
        else: cur+=ch
    out.append(cur); return out
pages=[]
for p in range(0,len(fr),6):
    pg=Image.new('RGB',(PW,PH),'white'); d=ImageDraw.Draw(pg)
    d.text((60,40),f'Ep15 스토리보드  ({p//6+1}/{(len(fr)+5)//6})',font=ImageFont.truetype(FD+'/Pretendard-Bold.otf',34),fill=(25,25,25))
    for k,f in enumerate(fr[p:p+6]):
        x=60+(k%3)*380; y=110+(k//3)*820
        t=Image.open('sb_out/'+f['file']).convert('RGB').resize((340,604),Image.LANCZOS); pg.paste(t,(x,y)); d.rectangle((x,y,x+339,y+603),outline=(180,180,180),width=2)
        d.text((x,y+616),f"#{f['n']:02d}  {f['scene']}",font=fb,fill=(25,25,25))
        for q,l in enumerate(wrap(d,f['desc'],fr_,340)[:5]): d.text((x,y+652+q*26),l,font=fr_,fill=(60,60,60))
    pages.append(pg)
pages[0].save('sb_out/Ep15_storyboard_A4.pdf',save_all=True,append_images=pages[1:],resolution=150)
shutil.copy('sb_out/Ep15_storyboard_A4.pdf',D+'/f/Ep15_storyboard_A4.pdf'); print(len(fr),len(pages))
