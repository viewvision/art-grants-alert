# Pixel insert animation (8fps loop) built on the reference cell grid
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__))
G=np.array(Image.open(f'{D}/ref_grid.png').convert('RGB')).astype(np.uint8); G[:21]=0
K=np.array([0,0,0],np.uint8); Y=np.array([255,211,0],np.uint8); W=np.array([255,255,255],np.uint8)
LB=np.array([255,243,137],np.uint8); BULB=np.array([255,240,90],np.uint8); RED=np.array([230,60,40],np.uint8)
def move(g,r0,r1,c0,c1,dy,dx,fill=K):
    src=g[r0:r1+1,c0:c1+1].copy(); g[r0:r1+1,c0:c1+1]=fill
    g[r0+dy:r1+1+dy,c0+dx:c1+1+dx]=np.where((src==K).all(2,keepdims=True),g[r0+dy:r1+1+dy,c0+dx:c1+1+dx],src)
    return g
def brows_up(g,r0,r1,c0,c1):
    reg=g[r0:r1+1,c0:c1+1]; blk=(reg==K).all(2)
    # only black cells surrounded by yellow (brows), ignore outline: require yellow above
    cells=[(r0+i,c0+j) for i,j in zip(*np.where(blk)) if (g[r0+i-1,c0+j]==Y).all() or (g[r0+i+1,c0+j]==Y).all()]
    for r,c in cells: g[r,c]=Y
    for r,c in cells: g[r-1,c]=K
    return g
def put(g,cells,col):
    for r,c in cells: g[r,c]=col
    return g
def pupils(g,lens_cols,rows,dx):
    # lens interiors: redraw white then black pupil 2 wide at bottom-right shifted by dx
    for c0 in lens_cols:
        for r in rows:
            for c in range(c0,c0+5): g[r,c]=W
        for r in rows[1:]:
            for c in (c0+3+dx,c0+4+dx): g[r,c]=K
    return g
def bulb(g,cx,top):
    cells=[(top,cx-1),(top,cx),(top,cx+1),(top+1,cx-2),(top+1,cx-1),(top+1,cx),(top+1,cx+1),(top+1,cx+2),(top+2,cx-2),(top+2,cx-1),(top+2,cx),(top+2,cx+1),(top+2,cx+2),(top+3,cx-1),(top+3,cx),(top+3,cx+1)]
    put(g,cells,BULB); put(g,[(top+4,cx-1),(top+4,cx),(top+4,cx+1)],np.array([170,170,170],np.uint8))
    put(g,[(top+1,cx-4),(top-1,cx-3),(top+1,cx+4),(top-1,cx+3),(top-2,cx)],W)  # sparkle rays
    return g
def sweat(g,r,c):
    return put(g,[(r,c),(r+1,c-1),(r+1,c),(r+2,c)],np.array([120,200,255],np.uint8))

def left_frames():
    B=G[:, :40].copy()
    fs=[]
    def base(): return B.copy()
    seq=[]
    for k in range(4):
        g=base(); move(g,47,50,13,19,1,0); move(g,46,50,27,31,-2,0); put(g,[(53,19+ (k%3)*3)],Y); pupils(g,[15,24],[33,34,35,36],-1); seq.append(g)
        g=base(); move(g,47,50,13,19,-2,0); move(g,46,50,27,31,1,0); put(g,[(55,22+(k%2)*3)],Y); pupils(g,[15,24],[33,34,35,36],0); seq.append(g)
    g=base(); move(g,47,50,13,19,1,0); move(g,46,50,27,31,1,0); sweat(g,27,31); seq+= [g,g]
    # idea! brows up + bulb
    for n in range(5):
        g=base(); brows_up(g,28,30,15,29); pupils(g,[15,24],[33,34,35,36],-1); bulb(g,20,17 if n%2==0 else 16); seq.append(g)
    return seq
def right_frames():
    B=G[:, 44:].copy()  # col offset 44
    o=44; seq=[]
    pencil=(43,45,52-o,53-o)
    path=[(0,0),(1,1),(1,3),(0,5),(1,7),(1,9),(0,11),(1,13)]
    lines=[]
    for k,(dy,dx) in enumerate(path):
        g=B.copy()
        # head bob every other frame
        if k%2: move(g,22,45,54-o,72-o,1,0,fill=K)
        # draw progressive line on paper row 54
        for c in range(55-o,55-o+dx+1): g[54,c]=np.array([87,65,38],np.uint8)
        r0,r1,c0,c1=pencil; move(g,r0,r1,c0,c1,9+dy,3+dx)
        seq.append(g)
    for n in range(5):
        g=B.copy(); brows_up(g,28,30,56-o,72-o)
        for c in range(55-o,69-o): g[54,c]=np.array([87,65,38],np.uint8)
        bulb(g,63-o,16 if n%2==0 else 15); seq.append(g)
    return seq
def render(seq,crop,block,title=True):
    r0,r1,c0,c1=crop; outs=[]
    fb=ImageFont.truetype(sys.argv[1]+'/Pretendard-Bold.otf',64); fs=ImageFont.truetype(sys.argv[1]+'/Pretendard-Bold.otf',34)
    for g in seq:
        sub=g[r0:r1,c0:c1]; im=Image.fromarray(sub).resize(((c1-c0)*block,(r1-r0)*block),Image.NEAREST)
        cv=Image.new('RGB',(720,820),(0,0,0)); cv.paste(im,((720-im.width)//2,820-im.height-30))
        if title:
            d=ImageDraw.Draw(cv); d.text((360,58),'며칠 후',font=fb,fill='white',anchor='mm'); d.text((360,118),'사업계획 고민 중인 건축사',font=fs,fill=(255,211,0),anchor='mm')
        outs.append(cv)
    return outs
L=render(left_frames(),(14,59,2,38),13); R=render(right_frames(),(14,59,0,36),13)
for name,fr in (('arch_calc',L),('arch_draw',R)):
    fr[0].save(f'{D}/{name}.gif',save_all=True,append_images=fr[1:],duration=120,loop=0)
print(len(L),len(R))
