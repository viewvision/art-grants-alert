#!/usr/bin/env python3
# Ep14 messenger UI base assets for AE (title/time/messages are added as AE layers)
import sys
from PIL import Image, ImageDraw, ImageFont
FD=sys.argv[1]; CH=sys.argv[2]
W,H=1080,1920; BG=(166,186,206); INK=(25,25,25)
def F(w,s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf",s)
img=Image.new('RGB',(W,H),BG); img.save('ui_bg.png')
o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
for i,h in enumerate([14,22,30,38]): d.rounded_rectangle((800+i*16,92-h,810+i*16,92),3,fill=INK)
d.rounded_rectangle((900,62,980,94),12,fill=INK)
d.ellipse((40,150,150,260),fill=(226,234,242),outline=(200,210,222),width=2)
d.line([(108,178),(80,205),(108,232)],fill=INK,width=7,joint='curve')
d.rounded_rectangle((830,150,1040,260),55,fill=(226,234,242),outline=(200,210,222),width=2)
d.ellipse((868,183,904,219),outline=INK,width=6); d.line([(900,215),(915,230)],fill=INK,width=6)
for y in (186,205,224): d.line([(960,y),(1002,y)],fill=INK,width=6)
o.save('ui_header.png')
o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
d.rectangle((0,1770,W,H),fill=BG+(255,))
d.rounded_rectangle((50,1800,1030,1890),45,fill=(236,241,246),outline=(205,214,224),width=2)
d.ellipse((66,1812,138,1878),fill='white'); d.text((102,1845),'+',font=F('Medium',56),fill=INK,anchor='mm')
d.text((170,1845),'메시지 입력',font=F('Regular',40),fill=(150,158,168),anchor='lm')
o.save('ui_input.png')
def av(src,box,out,size=192):
    im=Image.open(src).convert('RGBA').crop(box).resize((size,size),Image.LANCZOS)
    m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).ellipse((0,0,size*4-1,size*4-1),fill=255)
    im.putalpha(m.resize((size,size),Image.LANCZOS)); im.save(out)
av(f"{CH}/client_ref_34.png",(426,120,726,420),'avatar_client.png')
av(f"{CH}/architect_ref_34.png",(230,80,630,480),'avatar_architect.png')
