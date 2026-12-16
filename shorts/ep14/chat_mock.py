#!/usr/bin/env python3
# Ep14 messenger mockup (layout reference only, original design)
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD=sys.argv[1]; OUT=sys.argv[2]; CH=sys.argv[3]
W,H=1080,1920
def F(w,s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf",s)
BG=(166,186,206); YEL=(255,214,10); INK=(25,25,25); GREY=(110,118,128)

def avatar(src,box,size):
    im=Image.open(src).convert('RGB').crop(box).resize((size,size),Image.LANCZOS)
    m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).ellipse((0,0,size*4-1,size*4-1),fill=255)
    m=m.resize((size,size),Image.LANCZOS); return im,m
CLI=avatar(f"{CH}/client_ref_34.png",(426,120,726,420),96)

def wrap(d,text,font,maxw):
    lines=[]
    for para in text.split('\n'):
        cur=''
        for ch in para:
            if d.textlength(cur+ch,font=font)>maxw and cur: lines.append(cur); cur=ch
            else: cur+=ch
        lines.append(cur)
    return lines

def frame(title,msgs,clock='3:56'):
    img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    # status bar
    d.text((110,52),clock,font=F('SemiBold',44),fill=INK)
    for i,h in enumerate([14,22,30,38]): d.rounded_rectangle((800+i*16,92-h,810+i*16,92),3,fill=INK)
    d.rounded_rectangle((900,62,980,94),12,fill=INK)
    # header (frosted pill buttons)
    d.ellipse((40,150,150,260),fill=(226,234,242),outline=(200,210,222),width=2)
    d.line([(108,178),(80,205),(108,232)],fill=INK,width=7,joint='curve')
    d.text((540,205),title,font=F('Bold',50),fill=INK,anchor='mm')
    d.rounded_rectangle((830,150,1040,260),55,fill=(226,234,242),outline=(200,210,222),width=2)
    d.ellipse((868,183,904,219),outline=INK,width=6); d.line([(900,215),(915,230)],fill=INK,width=6)
    for y in (186,205,224): d.line([(960,y),(1002,y)],fill=INK,width=6)
    y=320; fb=F('Medium',42); fn=F('Medium',34); ft=F('Regular',30)
    last=None
    for m in msgs:
        who=m[0]; text=m[1]; t=m[2] if len(m)>2 else ''
        if who=='date':
            tw=d.textlength(text,font=fn)+60
            d.rounded_rectangle((540-tw/2,y,540+tw/2,y+64),32,fill=(150,170,190)); d.text((540,y+32),text,font=fn,fill=INK,anchor='mm'); y+=100; last=None; continue
        if who=='file':
            side=m[2]; name=text
            x0=150 if side=='L' else W-40-560
            d.rounded_rectangle((x0,y,x0+560,y+120),36,fill='white' if side=='L' else YEL)
            d.rounded_rectangle((x0+24,y+22,x0+100,y+98),18,fill=(70,80,95))
            d.text((x0+62,y+60),'ZIP' if name.endswith('zip') else name.split('.')[-1].upper(),font=F('Bold',24),fill='white',anchor='mm')
            d.text((x0+122,y+36),name,font=F('SemiBold',38),fill=INK); d.text((x0+122,y+82),'용량 12.4MB · 저장',font=F('Regular',26),fill=GREY)
            y+=150; last=None; continue
        lines=wrap(d,text,fb,560); lh=56; bh=len(lines)*lh+44
        bw=max(d.textlength(l,font=fb) for l in lines)+60
        if who=='L':
            if last!='L':
                img.paste(CLI[0],(30,y),CLI[1]); d.text((150,y),m[3] if len(m)>3 else '',font=fn,fill=INK); y+=50
            x0=150; d.rounded_rectangle((x0,y,x0+bw,y+bh),40,fill='white')
            for i,l in enumerate(lines): d.text((x0+30,y+22+i*lh),l,font=fb,fill=INK)
            if t: d.text((x0+bw+16,y+bh-6),t,font=ft,fill=(60,70,85),anchor='ls')
        else:
            x1=W-40; x0=x1-bw; d.rounded_rectangle((x0,y,x1,y+bh),40,fill=YEL)
            for i,l in enumerate(lines): d.text((x0+30,y+22+i*lh),l,font=fb,fill=INK)
            if t: d.text((x0-16,y+bh-6),t,font=ft,fill=(60,70,85),anchor='rs')
        y+=bh+26; last=who
    # input bar
    d.rounded_rectangle((50,1800,1030,1890),45,fill=(236,241,246),outline=(205,214,224),width=2)
    d.ellipse((66,1812,138,1878),fill='white'); d.text((102,1845),'+',font=F('Medium',56),fill=INK,anchor='mm')
    d.text((170,1845),'메시지 입력',font=F('Regular',40),fill=(150,158,168),anchor='lm')
    return img

N='건물 안사신 분'
s01=frame(N,[('date','2026년 12월 16일 수요일'),
  ('L','안녕.. 하세요? 건축사님','오후 7:49',N),
  ('L','그때 건물 사는거 포기한..ㅎㅎ','오후 7:49'),
  ('R','누구?','오후 7:50'),
  ('R','아 ㅎㅎ 그때 그..','오후 7:51')],'7:51')
s02=frame(N,[('L','제가 이번에는 신축을 ㅎㅎ\n임대도 잘되고 건물도 멋졌으면 좋겠어요!!\n아직 땅도 안샀눈~~데 너무 빨리 연락했나요?','오후 7:52',N),
  ('R','놉!\n오히려 GOOD. 땅을 한번 볼까요?\n사업계획부터 같이 GOGO','오후 7:53'),
  ('L','호호 역시 건축사님과는 말이 통할거라고 생각했어요. 후보지는 두군데에요.','오후 7:55',N),
  ('file','땅1.zip','L'),('file','땅2.zip','L'),
  ('R','음. 딱봐도 땅1이 느좋.\n둘다 살펴보고 톡 드릴께요.','오후 7:58')],'7:58')
s01.save(OUT+'_s01.png'); s02.save(OUT+'_s02.png')
c=Image.new('RGB',(W*2+40,H),'white'); c.paste(s01,(0,0)); c.paste(s02,(W+40,0)); c.save(OUT+'_both.png')
