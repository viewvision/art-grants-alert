#!/usr/bin/env python3
# Ep14 storyboard frames (messenger mockups) + sheet pages
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FD, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W,H=1080,1920; BG=(166,186,206); YEL=(255,214,10); INK=(25,25,25); GREY=(70,80,95)
def F(w,s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf",s)
def P(n): return os.path.join(SRC,n)
def circ(im,size):
    im=im.convert('RGBA').resize((size,size),Image.LANCZOS)
    m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).ellipse((0,0,size*4-1,size*4-1),fill=255)
    im.putalpha(m.resize((size,size),Image.LANCZOS)); return im
AV_CLIENT=Image.open(P('avatar_client.png')).convert('RGBA')
AV_EXT=None
if os.path.exists(P('exterior.png')):
    e=Image.open(P('exterior.png')).convert('RGB'); s=min(e.size); AV_EXT=circ(e.crop(((e.width-s)//2,(e.height-s)//2,(e.width+s)//2,(e.height+s)//2)),96)

def wrap(d,text,font,maxw):
    out=[]
    for para in text.split('\n'):
        cur=''
        for ch in para:
            if d.textlength(cur+ch,font=font)>maxw and cur: out.append(cur); cur=ch
            else: cur+=ch
        out.append(cur)
    return out

def _bb(im):
    g=im.convert('L').point(lambda v:255 if v<235 else 0); return g, (g.getbbox() or (0,0,im.width,im.height))
def chest_box(name, aw, ah, chest=0.46, pad=40, maxw_ratio=1.25, shift=0, src=None):
    """crop chest-up box of aspect aw:ah, centered on the head"""
    im=Image.open(P(name)).convert('RGB'); g,bb=_bb(im); bh=bb[3]-bb[1]
    top=bb[1]-pad; hgt=int(bh*chest)+pad
    head=g.crop((0,bb[1],im.width,bb[1]+int(bh*0.16))).getbbox(); hc=(head[0]+head[2])/2
    reg=g.crop((0,bb[1],im.width,bb[1]+int(bh*chest))).getbbox()
    w=max(hgt*aw/ah, (reg[2]-reg[0])+2*pad); w=min(w, hgt*aw/ah*maxw_ratio); h=w*ah/aw
    cx=min(max(hc,(reg[0]+reg[2])/2 - 0),hc) if False else (hc+(reg[0]+reg[2])/2)/2
    top+=int(shift*h)
    box=(int(cx-w/2),int(top),int(cx+w/2),int(top+h))
    if src: im=Image.open(P(src)).convert('RGB')
    out=Image.new('RGB',(box[2]-box[0],box[3]-box[1]),'white'); out.paste(im.crop(box).convert('RGB'),(0,0))
    # crop() pads outside with black: repaint outside-image regions white
    ox,oy=-box[0],-box[1]; m=Image.new('L',out.size,255); ImageDraw.Draw(m).rectangle((ox,oy,ox+im.width-1,oy+im.height-1),fill=0); out.paste('white',mask=m)
    return out.resize((aw,ah),Image.LANCZOS)
JC={'zz_client_kooo.png':'jc_kooo','zz_arch_thumb.png':'jm_arch_thumb','zz_arch_scratch.png':'jm_arch_who','zz_arch_aha.png':'jm_arch_aha','zz_arch_sweat.png':'jm_arch_sweat','arch_fist.png':'jm_arch_fire','client_shy.png':'jc_client_shy','zz_client_shy_cat.png':'jc_client_shy_cat','zz_client_thumbs.png':'jm_client_clap','zz_client_run.png':'jm_client_run','zz_client_cheok.png':'jm_client_cheok','zz_cheok_factory.png':'jm_cheok_factory','zz_client_bow.png':'jc_client_bow'}
def jjal(name, size=420, label=None):
    jc=os.path.join(os.path.dirname(os.path.abspath(SRC)),'ae_assets','%s.png'%JC.get(name,'-'))
    if not label and os.path.exists(jc): return Image.open(jc).convert('RGBA').resize((size,size),Image.LANCZOS)
    _im=Image.open(P(name))
    card=_im.convert('RGB').resize((size,size),Image.LANCZOS) if _im.width==_im.height else chest_box(name,size,size)
    d=ImageDraw.Draw(card); d.rounded_rectangle((0,0,size-1,size-1),30,outline=(215,220,228),width=3)
    if label:
        d.rectangle((0,0,size-1,size-1),outline=(230,60,60),width=6)
        d.rounded_rectangle((10,10,10+d.textlength(label,font=F('Bold',24))+24,48),10,fill=(230,60,60)); d.text((22,14),label,font=F('Bold',24),fill='white')
    return card

def char_card(name, maxw=420, label=None):
    """crop character on white to a card"""
    im=Image.open(P(name)).convert('RGB')
    g=im.convert('L').point(lambda v:255 if v<235 else 0); bb=g.getbbox() or (0,0,im.width,im.height)
    pad=60; bb=(max(0,bb[0]-pad),max(0,bb[1]-pad),min(im.width,bb[2]+pad),min(im.height,bb[3]+pad))
    im=im.crop(bb); s=min(maxw/im.width, 560/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    card=Image.new('RGB',(im.width,im.height),'white'); card.paste(im,(0,0))
    if label:
        d=ImageDraw.Draw(card); d.rectangle((0,0,card.width-1,card.height-1),outline=(230,60,60),width=6)
        d.rounded_rectangle((10,10,10+d.textlength(label,font=F('Bold',26))+24,52),10,fill=(230,60,60))
        d.text((22,16),label,font=F('Bold',26),fill='white')
    return card

def chat(title, msgs, clock='7:51', input_text=None, title_hl=False, profile='client', dim=False):
    img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    fb=F('Medium',42); fn=F('Medium',32); ft=F('Regular',28)
    # layout pass: compute blocks then keep last ones that fit
    blocks=[]
    last=None
    for m in msgs:
        k=m[0]
        if k in ('date','sys'):
            blocks.append(('pill',m[1],100)); last=None
        elif k=='typing':
            blocks.append(('typing',m[1],110)); last=None
        elif k=='file':
            blocks.append(('file',m,150)); last=m[2]
        elif k=='img':
            card=m[1]; blocks.append(('img',m,card.height+(60 if m[2]=='L' and last!='L' else 0)+30)); last=m[2]
        else:
            lines=wrap(d,m[1],fb,680); bh=len(lines)*56+44
            head=50 if (k=='L' and last!='L') else 0
            blocks.append(('msg',(m,lines,bh,head),bh+26+head)); last=k
    top=310; bottom=1770; total=sum(b[2] for b in blocks)
    while total>bottom-top and blocks: total-=blocks[0][2]; blocks.pop(0)
    y=top
    for kind,data,h in blocks:
        if kind=='pill':
            tw=d.textlength(data,font=fn)+60
            d.rounded_rectangle((540-tw/2,y,540+tw/2,y+60),30,fill=(140,160,182)); d.text((540,y+30),data,font=fn,fill='white',anchor='mm')
        elif kind=='typing':
            side=data; x0=150 if side=='L' else W-40-160
            if side=='L': img.paste(AV_CLIENT.resize((96,96)),(30,y),AV_CLIENT.resize((96,96)))
            d.rounded_rectangle((x0,y,x0+160,y+84),40,fill='white' if side=='L' else YEL)
            for i in range(3): d.ellipse((x0+40+i*30,y+34,x0+56+i*30,y+50),fill=(120,128,140))
        elif kind=='file':
            m=data; side=m[2]; name=m[1]
            x0=150 if side=='L' else W-40-580
            d.rounded_rectangle((x0,y,x0+580,y+120),36,fill='white' if side=='L' else YEL)
            ext=name.split('.')[-1].upper()
            col={'DOCX':(40,90,180),'ZIP':(70,80,95),'PPT':(210,90,50),'PDF':(200,50,50),'JPG':(60,140,90)}.get(ext,(70,80,95))
            d.rounded_rectangle((x0+24,y+22,x0+100,y+98),18,fill=col); d.text((x0+62,y+60),ext,font=F('Bold',24),fill='white',anchor='mm')
            d.text((x0+122,y+30),name,font=F('SemiBold',36),fill=INK); d.text((x0+122,y+78),'파일 · 저장',font=F('Regular',26),fill=GREY)
        elif kind=='img':
            m=data; card=m[1]; side=m[2]; yy=y
            if side=='L':
                if h>card.height+30: img.paste(AV_CLIENT.resize((96,96)),(30,y),AV_CLIENT.resize((96,96))); yy=y+50
                x0=150
            else: x0=W-40-card.width
            mask=Image.new('L',card.size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,card.width-1,card.height-1),30,fill=255)
            img.paste(card,(x0,yy),card if card.mode=='RGBA' else mask)
        else:
            m,lines,bh,head=data; k=m[0]; t=m[2] if len(m)>2 else ''
            bw=max(d.textlength(l,font=fb) for l in lines)+60
            if k=='L':
                if head:
                    av=AV_EXT if (profile=='ext' and AV_EXT is not None) else AV_CLIENT.resize((96,96))
                    img.paste(av,(30,y),av); d.text((150,y),title if len(m)<4 else m[3],font=fn,fill=INK); y+=50
                x0=150; d.rounded_rectangle((x0,y,x0+bw,y+bh),40,fill='white')
                for i,l in enumerate(lines): d.text((x0+30,y+22+i*56),l,font=fb,fill=INK)
                if t: d.text((x0+bw+14,y+bh-6),t,font=ft,fill=GREY,anchor='ls')
                y-=head
            else:
                x1=W-40; x0=x1-bw; d.rounded_rectangle((x0,y,x1,y+bh),40,fill=YEL)
                for i,l in enumerate(lines): d.text((x0+30,y+22+i*56),l,font=fb,fill=INK)
                if t: d.text((x0-14,y+bh-6),t,font=ft,fill=GREY,anchor='rs')
        y+=h
    # header
    d.rectangle((0,0,W,290),fill=BG)
    d.text((110,52),clock,font=F('SemiBold',44),fill=INK)
    for i,hh in enumerate([14,22,30,38]): d.rounded_rectangle((800+i*16,92-hh,810+i*16,92),3,fill=INK)
    d.rounded_rectangle((900,62,980,94),12,fill=INK)
    d.ellipse((40,150,150,260),fill=(226,234,242),outline=(200,210,222),width=2)
    d.line([(108,178),(80,205),(108,232)],fill=INK,width=7,joint='curve')
    tf=F('Bold',50)
    if d.textlength(title,font=tf)>560: tf=F('Bold',int(50*560/d.textlength(title,font=tf)))
    if title_hl:
        tw=d.textlength(title,font=tf); d.rounded_rectangle((540-tw/2-24,168,540+tw/2+24,244),20,fill=YEL)
    d.text((540,205),title,font=tf,fill=INK,anchor='mm')
    d.rounded_rectangle((830,150,1040,260),55,fill=(226,234,242),outline=(200,210,222),width=2)
    d.ellipse((868,183,904,219),outline=INK,width=6); d.line([(900,215),(915,230)],fill=INK,width=6)
    for yy in (186,205,224): d.line([(960,yy),(1002,yy)],fill=INK,width=6)
    # input
    d.rectangle((0,1775,W,H),fill=BG)
    d.rounded_rectangle((50,1800,1030,1890),45,fill=(236,241,246),outline=(205,214,224),width=2)
    d.ellipse((66,1812,138,1878),fill='white'); d.text((102,1845),'+',font=F('Medium',56),fill=INK,anchor='mm')
    if input_text: d.text((170,1845),input_text,font=F('Medium',42),fill=INK,anchor='lm')
    else: d.text((170,1845),'메시지 입력',font=F('Regular',40),fill=(150,158,168),anchor='lm')
    if dim: img=ImageEnhance.Brightness(img).enhance(0.45)
    return img

def videocall(big, small, sub, think=None, share=None, big_label='', small_label='', who='', shift=0, src=None, share_sub='화면 공유 중', name='최수집'):
    img=Image.new('RGB',(W,H),(38,42,50))
    b=chest_box(big,W,1380,chest=0.36,pad=60,maxw_ratio=1.0,shift=shift,src=src); img.paste(b,(0,260))
    d=ImageDraw.Draw(img)
    d.rectangle((0,0,W,260),fill=(38,42,50))
    d.text((540,120),name,font=F('Bold',50),fill='white',anchor='mm')
    d.text((540,185),'영상통화 00:12',font=F('Regular',34),fill=(200,206,214),anchor='mm')
    # PIP with clear border
    pw,ph=300,400; sm=chest_box(small,pw,ph,chest=0.36,pad=40,maxw_ratio=1.0)
    mask=Image.new('L',(pw,ph),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,pw-1,ph-1),28,fill=255)
    X,Y=730,290
    d.rounded_rectangle((X-10,Y-10,X+pw+9,Y+ph+9),36,fill=(38,42,50))
    img.paste(sm,(X,Y),mask); d.rounded_rectangle((X-4,Y-4,X+pw+3,Y+ph+3),32,outline='white',width=6)
    if big_label: d.rounded_rectangle((40,290,40+d.textlength(big_label,font=F('SemiBold',30))+40,340),20,fill=(0,0,0)); d.text((60,296),big_label,font=F('SemiBold',30),fill='white')
    if share:
        sx,sy=(440,900) if think else (440,1180)
        d.rounded_rectangle((sx,sy,sx+580,sy+140),30,fill='white',outline=(200,205,212),width=3); d.rounded_rectangle((sx+24,sy+26,sx+104,sy+114),16,fill=(200,50,50)); d.text((sx+64,sy+70),'PDF',font=F('Bold',26),fill='white',anchor='mm')
        d.text((sx+130,sy+40),share,font=F('SemiBold',38),fill=INK); d.text((sx+130,sy+88),share_sub,font=F('Regular',28),fill=(200,50,50) if share_sub!='화면 공유 중' else GREY)
    if think:
        lines=wrap(d,think,F('Medium',38),700); hh=len(lines)*52
        d.ellipse((70,1130,1010,1130+hh+170),fill='white',outline=INK,width=4)
        for r,(cx,cy) in [(22,(760,1130-30)),(14,(800,1130-80))]: d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='white',outline=INK,width=4)
        for i,l in enumerate(lines): d.text((540,1215+i*52),l,font=F('Medium',38),fill=INK,anchor='mt')
    # subtitle: centered, bottom, caption style
    if sub:
        f=F('Bold',50); lines=wrap(d,sub,f,940); y0=1600-len(lines)*66
        if who: d.text((540,y0-46),who,font=F('Bold',34),fill=YEL,anchor='mt',stroke_width=5,stroke_fill=(0,0,0))
        for i,l in enumerate(lines): d.text((540,y0+i*66),l,font=f,fill='white',anchor='mt',stroke_width=7,stroke_fill=(0,0,0))
    d.rectangle((0,1640,W,H),fill=(38,42,50))
    for i,(c,lab) in enumerate([((70,76,88),'마이크'),((70,76,88),'카메라'),((230,60,60),'종료')]):
        cx=240+i*300; d.ellipse((cx-70,1690,cx+70,1830),fill=c); d.text((cx,1760),lab,font=F('SemiBold',30),fill='white',anchor='mm')
    return img

def profile_view(name):
    bgim=EXT.resize((W,int(EXT.height*W/EXT.width))); s2=max(W/bgim.width,H/bgim.height)
    bgim=bgim.resize((int(bgim.width*s2)+1,int(bgim.height*s2)+1)).crop((0,0,W,H))
    img=ImageEnhance.Brightness(bgim.filter(ImageFilter.GaussianBlur(30))).enhance(0.6); d=ImageDraw.Draw(img)
    d.line((80,100,130,150),fill='white',width=7); d.line((130,100,80,150),fill='white',width=7)
    av=circ(EXT_SQ,360); img.paste(av,(360,980),av); d.ellipse((356,976,724,1344),outline='white',width=6)
    d.text((540,1420),name,font=F('Bold',64),fill='white',anchor='mm')
    d.text((540,1500),'밤티 탈출 중',font=F('Medium',38),fill=(235,238,242),anchor='mm')
    d.line((0,1620,W,1620),fill=(255,255,255),width=2)
    for i,lab in enumerate(['1:1 채팅','통화하기','영상통화']):
        cx=240+i*300; d.ellipse((cx-50,1660,cx+50,1760),outline='white',width=4); d.text((cx,1800),lab,font=F('Medium',32),fill='white',anchor='mm')
    return img

def recall():
    m=Image.open(P('money.png')).convert('RGB').resize((W,H))
    m=ImageEnhance.Color(m).enhance(0.35); m=ImageEnhance.Brightness(m).enhance(0.9)
    sep=Image.new('RGB',(W,H),(112,84,50)); m=Image.blend(m,sep,0.25)
    d=ImageDraw.Draw(m)
    for t in range(0,40,4): d.rectangle((t,t,W-1-t,H-1-t),outline=(255,255,255))
    d.rounded_rectangle((300,120,780,220),30,fill=(0,0,0)); d.text((540,170),'Ep09 회상',font=F('Bold',52),fill='white',anchor='mm')
    d.rounded_rectangle((90,1560,990,1720),30,fill='white'); d.text((540,1640),'(조금만 고치면 임대료가 쭉쭉~ 나올 줄 알았던 그때..)',font=F('Medium',36),fill=INK,anchor='mm')
    return m

def ending(base):
    img=ImageEnhance.Brightness(base).enhance(0.35).filter(ImageFilter.GaussianBlur(6)); d=ImageDraw.Draw(img)
    f=F('Black',116)
    for parts,yy in [([('사업의 ','w'),('시작','y'),('부터','w')],840),([('건물의 ','w'),('완성','y'),('까지','w')],990),([('건축사','y'),('와 함께','w')],1140)]:
        tw=sum(d.textlength(t,font=f) for t,_ in parts); x=540-tw/2
        for t,c in parts:
            d.text((x,yy),t,font=f,fill=YEL if c=='y' else 'white',anchor='lm',stroke_width=4,stroke_fill=(0,0,0)); x+=d.textlength(t,font=f)
    return img

def note(img,text,y=1640):
    d=ImageDraw.Draw(img); f=F('Bold',54); tw=d.textlength(text,font=f)
    if tw>900: f=F('Bold',int(54*900/tw)); tw=d.textlength(text,font=f)
    d.rounded_rectangle((540-tw/2-48,y,540+tw/2+48,y+112),28,fill=(230,60,60)); d.text((540,y+56),text,font=f,fill='white',anchor='mm')
    return img

def title_card(text):
    img=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(img); f=F('Bold',64)
    lines=text.split('\n'); y0=960-len(lines)*45
    for i,l in enumerate(lines): d.text((540,y0+i*90),l,font=f,fill='white',anchor='mm')
    return img

def intro_card(pic_name,name,lines,title=None):
    img=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(img)
    pic=Image.open(os.path.join(SRC,pic_name)).convert('RGB').resize((760,760),Image.NEAREST)
    img.paste(pic,(160,520))
    d.text((130,1350),name,font=F('Bold',48),fill='white')
    for k,l in enumerate(lines): d.text((130,1420+k*60),l,font=F('Regular',42),fill='white')
    if title:
        img=Image.blend(img,Image.new('RGB',(W,H),(0,0,0)),0.65); d=ImageDraw.Draw(img)
        tl=title.split('\n')
        d.text((540,900 if len(tl)==1 else 860),tl[0],font=F('Bold',110),fill='white',anchor='mm')
        for k,l in enumerate(tl[1:]): d.text((540,960+k*64),l,font=F('Medium',42),fill='white',anchor='mm')
    return img

def stamp(img,text):
    d=ImageDraw.Draw(img); f=F('Bold',60); tw=d.textlength(text,font=f)
    d.rounded_rectangle((540-tw/2-40,860,540+tw/2+40,980),40,fill=(0,0,0)); d.text((540,920),text,font=f,fill='white',anchor='mm')
    return img

# --- cards
def CC(n,label=None): return char_card(n,label=label)
NEW=lambda n,lab: CC(n, None) if os.path.exists(P(n)) and not n.startswith('PH_') else None
def pick(n,fallback,label):
    return jjal(n) if os.path.exists(P(n)) else jjal(fallback,label='임시: '+label)
J_SCRATCH=pick('zz_arch_scratch.png','arch_headhold.png','머리긁기 짤')
J_AHA=pick('zz_arch_aha.png','arch_palm.png','아하 짤')
J_SHY=pick('zz_client_shy_cat.png','client_shy.png','수줍 짤')
J_FIST=jjal('arch_fist.png')
J_SWEAT=pick('zz_arch_sweat.png','arch_neutral.png','땀 짤')
J_THUMB=pick('zz_client_thumbs.png','client_gesture.png','엄지척 짤')
J_CHEOK=jjal('zz_cheok_bm.png')
J_KOOO=jjal('zz_client_kooo.png')
J_ATHUMB=jjal('zz_arch_thumb.png')
J_BOW=jjal('zz_client_bow.png')
J_RUN=pick('zz_client_run.png','client_gesture.png','달리기 짤')
EXT=None
if os.path.exists(P('exterior.png')):
    e=Image.open(P('exterior.png')).convert('RGB'); s=480/e.width; EXT=e.resize((480,int(e.height*s)))
else:
    EXT=Image.new('RGB',(480,600),(120,140,160)); dd=ImageDraw.Draw(EXT)
    dd.rectangle((110,150,370,600),fill=(225,228,232),outline=INK,width=5); dd.rectangle((110,250,370,300),fill=YEL,outline=INK,width=5)
    for yy in (330,420,510):
        for xx in (140,220,300): dd.rectangle((xx,yy,xx+50,yy+60),fill=(160,190,215),outline=INK,width=3)
    dd.rounded_rectangle((60,40,420,120),16,fill=(255,255,255)); dd.text((240,80),'외관 이미지 (예정)',font=F('Bold',34),fill=INK,anchor='mm')
_s=min(EXT.size); EXT_SQ=EXT.crop(((EXT.width-_s)//2,(EXT.height-_s)//2,(EXT.width+_s)//2,(EXT.height+_s)//2)); AV_EXT=circ(EXT_SQ,96)
N1='건물 안사신 분'; N2='곧 땅사실 건축주'; N3='땅 사도 될 것 같은 건축주'

def contract_card():
    c=Image.new('RGB',(620,820),'white'); d=ImageDraw.Draw(c)
    d.rectangle((0,0,619,819),outline=(190,195,205),width=4)
    d.text((310,90),'기획업무 계약서',font=F('Bold',52),fill=INK,anchor='mm')
    for i in range(9): d.rounded_rectangle((70,190+i*50,550 if i%3 else 430,206+i*50),8,fill=(215,220,228))
    d.text((80,700),'건축주  고드림',font=F('Medium',34),fill=INK)
    sx,sy=440,660; d.ellipse((sx-80,sy-80,sx+80,sy+80),outline=(220,40,40),width=10)
    d.text((sx,sy),'쾅!',font=F('Black',60),fill=(220,40,40),anchor='mm')
    return c.rotate(-4,expand=True,fillcolor=(0,0,0))
def add_contract():
    s02d=[('R','음. 딱봐도 땅1이 느좋.','오후 7:58'),('R','먼저 기획업무 범위와 비용 췍 플리즈','오후 7:58'),('file','기획업무계약서.docx','R'),('file','비용내역서.pdf','R'),('L','헐 이렇게 자세하게 할수 있었네요^^^^\n그럼 기획부터 맡아주세요!!','오후 8:01')]
    add(chat(N1,s02d,'8:01'),'s02-5','(추가) 기획업무 범위·비용 → 기획업무계약서.docx, 비용내역서.pdf 전송 → "그럼 기획부터 맡아주세요!!"')
    s02e=s02d[2:]+[('L','잘 부탁드립니다~~~','오후 8:02'),('img',J_BOW,'L')]
    add(chat(N1,s02e,'8:02'),'s02-6a','(추가) "잘 부탁드립니다~~~" + 건축주 꾸벅 인사 짤')
    base=ImageEnhance.Brightness(chat(N1,s02e,'8:02')).enhance(0.4); cc=Image.open(P('zz_contract_px.png')).convert('RGBA').resize((768,768),Image.NEAREST)
    base.paste(cc,((W-cc.width)//2+78,(H-cc.height)//2-40),cc)
    add(base,'s02-6b','(추가) 톡 화면이 어두워지고 그 위에 "기획업무 계약서" 픽셀 인서트 등장 → 도장이 쾅! 찍힘 (충격선 깜박)')
    s02f=s02e+[('R','ㅎㅎ 네. 구체적으로 살펴보고\n톡 드릴께요.','오후 8:03')]
    add(chat(N1,s02f,'8:03'),'s02-7','(추가) "ㅎㅎ 네. 구체적으로 살펴보고 톡 드릴께요."')
frames=[]
def add(img,scene,desc): frames.append((img,scene,desc))
s01=[('date','2026년 12월 16일 수요일'),('L','안녕.. 하세요? 건축사님','오후 7:49'),('L','그때 건물 사는거 포기한..ㅎㅎ','오후 7:49')]
add(chat(N1,s01,'7:49'),'s01-1','건축사 폰에 메시지 도착. 대화방 이름 "건물 안사신 분" (상대 메시지 입력 중 "…" 후 말풍선 팝)')
add(note(chat(N1,s01,'7:50'),'대화방 이름: 건물 안사신 분'),'s01-2','대화방 이름은 줌인 없이 지문(빨간 자막)으로 강조 (웃음 포인트)')
s01b=s01+[('R','누구?','오후 7:50'),('img',J_SCRATCH,'R')]
add(chat(N1,s01b,'7:50'),'s01-3','건축사 "누구?" + 머리 긁는 짤')
s01c=s01+[('R','누구?','오후 7:50'),('img',J_AHA,'R'),('R','아 ㅎㅎ 그때 그..','오후 7:51')]
add(chat(N1,s01c,'7:51'),'s01-4','같은 자리의 짤이 긁적 → 아하!로 모션 변화 + "아 ㅎㅎ 그때 그.." → 회상으로 전환')
add(recall(),'회상','Ep09 돈 날리는 장면 회상 (세피아톤, 1.5초)')
s02=[('L','제가 이번에는 신축을 ㅎㅎ\n임대도 잘되고 건물도 멋졌으면\n좋겠어요!!\n아직 땅도 안샀눈~~데\n너무 빨리 연락했나요?','오후 7:52'),('img',J_SHY,'L')]
add(chat(N1,[('typing','L')],'7:52'),'s02-1','상대 입력 중 "…" 표시')
add(chat(N1,s02,'7:52'),'s02-2','건물주 신축 의뢰 + 수줍음 짤 (Ep09 영상 재사용)')
s02b=s02+[('R','놉!',''),('R','오히려 GOOD. 땅을 한번 볼까요?',''),('R','사업계획부터 같이 GOGO','오후 7:53'),('img',J_FIST,'R')]
add(chat(N1,s02b,'7:53'),'s02-3','건축사 답장 3개 말풍선으로 하나씩 팝 → 주먹 불끈 짤')
s02c=[('L','호호 역시 건축사님과는 말이 통할거라고 생각했어요. 후보지는 두군데에요.','오후 7:55'),('file','땅1.zip','L'),('file','땅2.zip','L'),('R','음. 딱봐도 땅1이 느좋.','오후 7:58')]
add(chat(N1,s02c,'7:58'),'s02-4','후보지 땅1.zip, 땅2.zip 각각 따로 업로드 → "딱봐도 땅1이 느좋"')
add_contract()
add(intro_card('zz_arch_plan.png','건축사 : 나건축',['설계를 통해 사업성을 검토하고 건물과 사업의','가치를 동시에 높이는 전문가.']),'s03-1a','건축사 소개 "건축사 : 나건축 / 설계를 통해 사업성을 검토하고 건물과 사업의 가치를 동시에 높이는 전문가." (픽셀 인서트)')
add(intro_card('zz_arch_plan.png','건축사 : 나건축',['설계를 통해 사업성을 검토하고 건물과 사업의','가치를 동시에 높이는 전문가.'],'며칠 후'),'s03-1b','화면이 어두워지며 그 위에 "며칠 후" 등장')
add(note(chat(N2,[('date','2026년 12월 20일 일요일')],'10:12'),'대화방 이름 변경: 곧 땅사실 건축주'),'s03-2','대화방 이름이 "곧 땅사실 건축주"로 바뀜. 줌인 없이 지문으로 강조 (웃음 포인트)')
s04=[('date','2026년 12월 20일 일요일'),('R','똑똑','오전 10:12'),('file','사업성검토.ppt','R'),('L','똑똑??;;;\n건축사님 연식이 ㅋㅋㅋ','오전 10:13',N2),('img',J_SWEAT,'R')]
add(chat(N2,s04,'10:13'),'s04-1','"똑똑" + 사업성검토.ppt → "연식이 ㅋㅋㅋ" + 건축사 땀 짤')
s04b=[('R','역시 땅1 여기가 낫겠어요.\n아파트랑 학교가 가깝고 블라블라… 의원과 학원 중심으로 계획해보죠.','오전 10:15'),('L','꺄악~ 건축사님 (엄지척)\n건축사님은 전에나 지금이나 참 믿음이가네요 호호','오전 10:16',N2)]
add(chat(N2,s04b,'10:16'),'s04-2','땅1 계획 설명 → "꺄악~ 건축사님 (엄지척)"')
s04c=s04b+[('R','임대전문가와도 검토 해볼께요.','오전 10:17'),('img',J_KOOO,'L')]
add(chat(N2,s04c,'10:17'),'s04-3','"임대전문가와도 검토 해볼께요." → 건축주 "크으으으오오오" 짤: 눈 질끈 감고 엄지척, 자막 "크으으으 / 오오오"가 한 글자씩 쌓임 (흰 글씨+보라 테두리, 1.2초 반복)')
s04c2=s04c+[('img',J_ATHUMB,'R')]
add(chat(N2,s04c2,'10:17'),'s04-3b','(추가) 이어서 건축사 엄지척 짤 (반짝이 깜박)')
s04d=s04c2+[('img',J_THUMB,'L')]
add(chat(N2,s04d,'10:17'),'s04-4','이어서 물개박수 짤 (척척 진행되는 것에 대한 감탄)')
EXPB='expert.png' if os.path.exists(P('expert.png')) else 'client_gesture.png'
add(intro_card('zz_expert_hunt.png','임대전문가 : 최수집',['동네를 돌아다니며 정보를 수집하고 사람 만나는','것을 좋아해서 돈을 쫓는 사냥꾼.']),'s05-0a','임대전문가 소개 "임대전문가 : 최수집 / 동네를 돌아다니며 정보를 수집하고 사람 만나는 것을 좋아해서 돈을 쫓는 사냥꾼." (픽셀 인서트)')
add(intro_card('zz_expert_hunt.png','임대전문가 : 최수집',['동네를 돌아다니며 정보를 수집하고 사람 만나는','것을 좋아해서 돈을 쫓는 사냥꾼.'],'며칠 후\n(임대전문가와 수요·면적·임대료 점검 화상회의)'),'s05-0b','화면이 어두워지며 그 위에 "며칠 후 (임대전문가와 수요·면적·임대료 점검 화상회의)" 등장')
add(videocall('zz_arch_aha.png',EXPB,'안녕하세요. 오랜만 입니다.',big_label='건축사',who='건축사',shift=0.1,src='zz_arch_aha_vc.png'),'s05-1a','최수집님과의 화상회의. 건축사가 먼저 인사 (보이스 추가)')
add(videocall(EXPB,'arch_neutral.png','오~ 안녕하십니까^^',big_label='최수집',who='최수집'),'s05-1','임대전문가와 영상통화(상반신 클로즈업). 손 흔들며 인사. 대사는 하단 중앙 자막 (실제 음성 삽입 검토)')
add(videocall('zz_arch_aha.png',EXPB,'지금 의원하고 학원으로 계획 중인데\n요즘 어느 정도 면적이 수요가 있나요?',share='땅1 면적표.pdf',big_label='건축사',who='건축사',shift=0.1,src='zz_arch_aha_vc.png'),'s05-2','건축사가 땅1 면적표.pdf 화면 공유하며 설명. 작은 화면은 경계선으로 구분')
add(videocall(EXPB,'arch_neutral.png','학원은 좀 더 넓게 원해요.\n임대료는 최근 계약 사례로 보면 블라블라',big_label='최수집',who='최수집'),'s05-3','전문가가 손으로 넓게 그리며 설명')
add(videocall(EXPB,'arch_neutral.png','',think='학원면적과 의원 면적을 좀 조정하면 되겠고, 임대수요를 늘리려면 주변건물보다 차별성을…',big_label='최수집',share='땅1 면적표.pdf',share_sub='면적표 수정 중…'),'s05-4','전문가가 말하는 중 건축사의 생각 말풍선. 공유 중인 면적표의 "면적표 수정 중…" 표시가 깜박깜박 (모션)')
add(intro_card('zz_client_dream.png','건축주 : 고드림.',['부동산 찾아보기를 즐기며, 사업을 꿈꾸는 드리머.']),'s06-0a','건축주 소개 "건축주 : 고드림. / 부동산 찾아보기를 즐기며, 사업을 꿈꾸는 드리머." (픽셀 인서트)')
add(intro_card('zz_client_dream.png','건축주 : 고드림.',['부동산 찾아보기를 즐기며, 사업을 꿈꾸는 드리머.'],'며칠 후'),'s06-0b','화면이 어두워지며 그 위에 "며칠 후" 등장')
add(note(chat(N3,[('date','2026년 12월 27일 일요일')],'9:02'),'대화방 이름 변경: 땅 사도 될 것 같은 건축주'),'s06-0c','대화방 이름이 "땅 사도 될 것 같은 건축주"로 바뀜. 지문으로 강조 (웃음 포인트)')
add(chat(N3,[('date','2026년 12월 27일 일요일')],'9:02',input_text='똑.'),'s06-1','며칠 후. 건축사가 "똑." 썼다가 지움 (입력창 타이핑 연출)')
s06=[('date','2026년 12월 27일 일요일'),('R','하이염.','오전 9:03'),('L','안녕하세요 건축사님~\n건축사님 연락만 기다리고 있었잖아요.','오전 9:04',N3),('file','예상사업수지2차.pdf','R'),('file','공간계획.pdf','R'),('R','의원·학원 면적은 이렇궁저렇궁.\n공사비랑 대출, 공실까지 반영했어요.','오전 9:05')]
add(chat(N3,s06,'9:05'),'s06-2','"하이염." → 건축주 인사 → 예상사업수지2차.pdf, 공간계획.pdf + 설명')
s06b=[('R','의원·학원 면적은 이렇궁저렇궁.\n공사비랑 대출, 공실까지 반영했어요.','오전 9:05'),('img',EXT,'R'),('R','외관은 이렇궁저렇궁 간판은 이렇게 달고.','오전 9:06'),('L','우와 이렇게 까지…전 생각도 못했는데.\n간판달면 밤티 날줄 알았는데…\n프필 바꿔야지.','오전 9:07',N3)]
add(chat(N3,s06b,'9:07'),'s06-3','설계제안이미지.jpg 전송 → "우와 이렇게 까지…" + "프필 바꿔야지"')
s06c=[('sys',N3+'님이 프로필 사진을 변경했습니다'),('L','진짜 처음부터 같이 보길 잘했네요!!!\n저 그럼 땅사러 GO~~~','오전 9:08',N3),('img',J_RUN,'L')]
add(profile_view(N3),'s06-4','(추가) 바뀐 프로필 사진 단독 화면: 외관 이미지 프로필 크게 보여주기')
add(chat(N3,s06c,'9:08',profile='ext'),'s06-5','건물주 프로필 사진이 설계제안 이미지로 변경 → "진짜 처음부터 같이 보길 잘했네요!!!" + "땅사러 GO~~~" + 달리기 짤')
add(ending(chat(N3,s06c,'9:08',profile='ext')),'엔딩','카피 3줄 모두 강조 (박스 없이 화이트+옐로우, 키워드 시작·완성·건축사 옐로우): 사업의 시작부터 / 건물의 완성까지 / 건축사와 함께')
add(Image.open(P('end_card_hips.png')).convert('RGB').resize((W,H)),'엔딩카드-1','엔딩 카드 (이전 회차와 동일 구성): 노란 문구 "땅을 살 때도" + "건축엔 건축사가 있습니다" + 서울특별시건축사회 로고. 캐릭터는 양손 허리 자세로 시작 (아래에서 올라오는 등장 없음)')
add(Image.open(P('end_card_point.png')).convert('RGB').resize((W,H)),'엔딩카드-2','1초에 팔을 올려 "있습니다"를 가리키는 자세로 바로 전환 (잔상 없이 컷 전환 + 살짝 튕김)')

add(Image.open(P('thumb_v1.png')).convert('RGB').resize((W,H)),'썸네일','(시안) 13.5초 카톡 장면(말풍선 + 크으으오오 건축주 + 엄지척 건축사)을 깔고, 위쪽 검정 띠에 후킹 문구 "땅 사기 전에 / 이 카톡 안 하면 / 손해봅니다" (키워드 옐로우)')

for i,(im,sc,ds) in enumerate(frames,1): im.save(f"{OUT}/{i:02d}_{sc}.png")
# sheet pages: 4 per page landscape
TW,TH=405,720; PW,PH=1900,1100
pages=[frames[i:i+4] for i in range(0,len(frames),4)]
for pi,pg in enumerate(pages,1):
    pg_img=Image.new('RGB',(PW,PH),'white'); d=ImageDraw.Draw(pg_img)
    d.text((50,30),f'Ep14 스토리보드  ({pi}/{len(pages)})',font=F('Bold',44),fill=INK)
    d.text((PW-50,40),'건물 안 사신 분의 귀환',font=F('Medium',32),fill=GREY,anchor='ra')
    for j,(im,sc,ds) in enumerate(pg):
        x=50+j*(TW+60); y=120
        t=im.resize((TW,TH),Image.LANCZOS); pg_img.paste(t,(x,y)); d.rectangle((x,y,x+TW-1,y+TH-1),outline=(180,180,180),width=2)
        n=(pi-1)*4+j+1
        d.text((x,y+TH+18),f'#{n:02d}  {sc}',font=F('Bold',32),fill=INK)
        for k,l in enumerate(wrap(d,ds,F('Regular',26),TW)): d.text((x,y+TH+64+k*36),l,font=F('Regular',26),fill=(60,60,60))
    pg_img.save(f"{OUT}/sheet_{pi:02d}.png")
print(len(frames),'frames',len(pages),'pages')
import json as _j
_j.dump([{'n':i,'scene':sc,'desc':ds,'file':f"{i:02d}_{sc}.png"} for i,(im,sc,ds) in enumerate(frames,1)],open(f"{OUT}/frames.json",'w'),ensure_ascii=False)
