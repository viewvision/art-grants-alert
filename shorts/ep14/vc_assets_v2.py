# s05 v2 parts: chrome/label with 최수집, share card 땅1 면적표.pdf (+ red "면적표 수정 중…" sub)
import sys
from PIL import Image, ImageDraw
sys.argv=['x',sys.argv[1],'sb_src','/tmp/_sbx']
src=open('storyboard.py').read(); src=src[:src.index("# --- cards")]
g={}; exec(compile(src,'sb','exec'),g)
F,INK,GREY=g['F'],g['INK'],g['GREY']
W,H=1080,1920; DK=(38,42,50,255); out='ae_assets'
ch=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ch)
d.rectangle((0,0,W,260),fill=DK); d.text((540,120),'최수집',font=F('Bold',50),fill='white',anchor='mm')
d.rectangle((0,1640,W,H),fill=DK)
for i,(c,lab) in enumerate([((70,76,88),'마이크'),((70,76,88),'카메라'),((230,60,60),'종료')]):
    cx=240+i*300; d.ellipse((cx-70,1690,cx+70,1830),fill=c); d.text((cx,1760),lab,font=F('SemiBold',30),fill='white',anchor='mm')
ch.save(f'{out}/vc_chrome_v2.png')
f=F('SemiBold',30); w=int(d.textlength('최수집',font=f))+40
c=Image.new('RGBA',(w,50),(0,0,0,0)); dd=ImageDraw.Draw(c); dd.rounded_rectangle((0,0,w-1,49),20,fill=(0,0,0,200)); dd.text((20,6),'최수집',font=f,fill='white'); c.save(f'{out}/vc_label_expert_v2.png')
def share(sub,col,name):
    c=Image.new('RGBA',(584,144),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((2,2,581,141),30,fill='white',outline=(200,205,212),width=3); d.rounded_rectangle((26,28,106,116),16,fill=(200,50,50)); d.text((66,72),'PDF',font=F('Bold',26),fill='white',anchor='mm')
    d.text((132,42),'땅1 면적표.pdf',font=F('SemiBold',38),fill=INK)
    if sub: d.text((132,90),sub,font=F('Bold' if col!=GREY else 'Regular',28),fill=col)
    c.save(f'{out}/{name}.png')
share('화면 공유 중',GREY,'vc_share_v2'); share('',GREY,'vc_share_v2_blank'); share('면적표 수정 중…',(220,40,40),'vc_share_v2_editing')
