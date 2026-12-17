# export s05 video-call AE parts (chest-up big frames, PIP, chrome, share card, think bubble)
import sys,os
from PIL import Image, ImageDraw
sys.argv=['x',sys.argv[1],'sb_src','/tmp/_sbx']
src=open('storyboard.py').read(); src=src[:src.index("# --- cards")]
g={}; exec(compile(src,'sb','exec'),g)
F,cb,wrap,INK,GREY=g['F'],g['chest_box'],g['wrap'],g['INK'],g['GREY']
W,H=1080,1920; DK=(38,42,50,255); out='ae_assets'
for n,f in [('vc2_expert','expert.png'),('vc2_arch_aha','zz_arch_aha.png'),('vc2_arch_neutral','arch_neutral.png')]:
    cb(f,1080,1380,chest=0.36,pad=60,maxw_ratio=1.0).save(f'{out}/{n}.png')
pw,ph=300,400
for n,f in [('pip_arch','arch_neutral.png'),('pip_expert','expert.png')]:
    c=Image.new('RGBA',(pw+20,ph+20),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle((0,0,pw+19,ph+19),36,fill=DK)
    sm=cb(f,pw,ph,chest=0.36,pad=40,maxw_ratio=1.0); m=Image.new('L',(pw,ph),0); ImageDraw.Draw(m).rounded_rectangle((0,0,pw-1,ph-1),28,fill=255)
    c.paste(sm,(10,10),m); d.rounded_rectangle((6,6,pw+13,ph+13),32,outline='white',width=6); c.save(f'{out}/{n}.png')
ch=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ch)
d.rectangle((0,0,W,260),fill=DK); d.text((540,120),'롱탕임 노씨',font=F('Bold',50),fill='white',anchor='mm')
d.rectangle((0,1640,W,H),fill=DK)
for i,(c,lab) in enumerate([((70,76,88),'마이크'),((70,76,88),'카메라'),((230,60,60),'종료')]):
    cx=240+i*300; d.ellipse((cx-70,1690,cx+70,1830),fill=c); d.text((cx,1760),lab,font=F('SemiBold',30),fill='white',anchor='mm')
ch.save(f'{out}/vc_chrome.png')
for n,lab in [('vc_label_expert','롱탕임 노씨'),('vc_label_arch','건축사')]:
    f=F('SemiBold',30); w=int(ImageDraw.Draw(ch).textlength(lab,font=f))+40
    c=Image.new('RGBA',(w,50),(0,0,0,0)); d=ImageDraw.Draw(c); d.rounded_rectangle((0,0,w-1,49),20,fill=(0,0,0,200)); d.text((20,6),lab,font=f,fill='white'); c.save(f'{out}/{n}.png')
c=Image.new('RGBA',(584,144),(0,0,0,0)); d=ImageDraw.Draw(c)
d.rounded_rectangle((2,2,581,141),30,fill='white',outline=(200,205,212),width=3); d.rounded_rectangle((26,28,106,116),16,fill=(200,50,50)); d.text((66,72),'PDF',font=F('Bold',26),fill='white',anchor='mm')
d.text((132,42),'땅1 계획안.pdf',font=F('SemiBold',38),fill=INK); d.text((132,90),'화면 공유 중',font=F('Regular',28),fill=GREY); c.save(f'{out}/vc_share.png')
think='학원면적과 의원 면적을 좀 조정하면 되겠고, 임대수요를 늘리려면 주변건물보다 차별성을…'
c=Image.new('RGBA',(W,700),(0,0,0,0)); d=ImageDraw.Draw(c); f=F('Medium',38); L=wrap(d,think,f,700); hh=len(L)*52; y=130
d.ellipse((70,y,1010,y+hh+170),fill='white',outline=INK,width=4)
for r,(cx,cy) in [(22,(760,y-30)),(14,(800,y-80))]: d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='white',outline=INK,width=4)
for i,l in enumerate(L): d.text((540,y+85+i*52),l,font=f,fill=INK,anchor='mt')
c.crop(c.getbbox()).save(f'{out}/vc_think.png'); print(c.getbbox())
# s06-4 profile view (static background, full frame)
e=Image.open('sb_src/exterior.png').convert('RGB'); s=min(e.size)
g['EXT']=e.resize((480,int(e.height*480/e.width))); g['EXT_SQ']=e.crop(((e.width-s)//2,(e.height-s)//2,(e.width+s)//2,(e.height+s)//2))
exec(compile(open('storyboard.py').read().split('def profile_view')[1].split('def recall')[0].join(['def profile_view','']),'pv','exec'),g)
g['profile_view']('곧 땅 사실분').save(f'{out}/pf_view.png')
# s05-2: architect raised, "!" beside face
cb('zz_arch_aha.png',1080,1380,chest=0.36,pad=60,maxw_ratio=1.0,shift=0.1,src='zz_arch_aha_vc.png').save(f'{out}/vc2_arch_aha_up.png')
