# 짤 GIF loops: body = largest alpha component, decos = other components; per-meme motion recipes
import numpy as np, os, sys
from PIL import Image
from scipy import ndimage
D=os.path.dirname(os.path.abspath(__file__)); A=f'{D}/../ae_assets'
S=840
def split(im):
    a=np.array(im)[...,3]>20
    lab,n=ndimage.label(ndimage.binary_dilation(a,iterations=3))
    sizes=ndimage.sum(a,lab,range(1,n+1)); main=1+int(np.argmax(sizes))
    arr=np.array(im)
    body=arr.copy(); body[(lab!=main)]=0
    decos=[]
    for k in range(1,n+1):
        if k==main or sizes[k-1]<30: continue
        d=arr.copy(); d[lab!=k]=0
        ys,xs=np.where(lab==k); decos.append((Image.fromarray(d),(xs.mean(),ys.mean())))
    return Image.fromarray(body),decos
def tf(im,dx=0,dy=0,rot=0,sx=1,sy=1,anchor=(S/2,S)):
    if sx!=1 or sy!=1:
        w,h=int(S*sx),int(S*sy); r=im.resize((w,h),Image.LANCZOS)
        c=Image.new('RGBA',(S,S)); ax,ay=anchor
        c.paste(r,(int(ax-ax*sx),int(ay-ay*sy)),r); im=c
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,center=anchor)
    if dx or dy:
        c=Image.new('RGBA',(S,S)); c.paste(im,(int(dx),int(dy)),im); im=c
    return im
def comp(layers):
    c=Image.new('RGBA',(S,S))
    for l in layers: c=Image.alpha_composite(c,l)
    return c
def radial(d,cen,k):  # push deco outward from center by k px
    (x,y)=d[1]; vx,vy=x-cen[0],y-cen[1]; n=max(1,(vx*vx+vy*vy)**.5)
    return tf(d[0],vx/n*k,vy/n*k)
def spin_disc(im,cx,cy,r,ang):
    arr=np.array(im); patch=im.crop((cx-r,cy-r,cx+r,cy+r)).rotate(ang,resample=Image.BICUBIC)
    m=Image.new('L',(2*r,2*r)); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((2,2,2*r-2,2*r-2),fill=255)
    out=im.copy(); out.paste(patch,(cx-r,cy-r),m); return out
def flame_mask(im):
    a=np.array(im).astype(int); r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    m=(al>20)&(r>200)&(g<170)&(b<90)
    o=np.array(im).copy(); o[~m]=0; return Image.fromarray(o)

R={}
def smear(a,b,dx,dy,lines=True):
    # ghost trail from pose a to b + speed lines on trailing side (kakao-style smear frame)
    out=Image.new('RGBA',(S,S))
    for g,al in [(a,0.3)]:
        arr=np.array(g).copy(); arr[...,3]=(arr[...,3]*al).astype(np.uint8)
        out=Image.alpha_composite(out,Image.fromarray(arr))
    if lines:
        from PIL import ImageDraw
        L=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(L)
        m=np.array(b)[...,3]>20
        n=(dx*dx+dy*dy)**.5 or 1; ux,uy=-dx/n,-dy/n
        sh=np.roll(np.roll(m,int(round(-ux*24)),1),int(round(-uy*24)),0)
        edge=m&~sh; ys,xs=np.where(edge)
        rng=np.random.default_rng(2)
        for k in range(9):
            i=rng.integers(len(xs)); x,y=xs[i],ys[i]; Ln=rng.integers(50,110)
            d.line((x+ux*12,y+uy*12,x+ux*(12+Ln),y+uy*(12+Ln)),fill=(25,25,25,255),width=6)
        out=Image.alpha_composite(out,L)
    out=Image.alpha_composite(out,b)
    return out
def seq(poses,order):
    fr=[]
    for item in order:
        if isinstance(item,tuple) and item[0]=='s':
            _,a,b,dx,dy=item; fr.append(smear(poses[a],poses[b],dx,dy))
        else:
            k,n=item; fr+= [poses[k] if not callable(poses[k]) else None]*0
            for j in range(n): fr.append(poses[k][j%len(poses[k])] if isinstance(poses[k],list) else poses[k])
    return fr
def who(im):
    body,decos=split(im)
    def P(rot,k): return comp([radial(d,(420,420),k) for d in decos]+[tf(body,rot=rot)])
    po={'A':[P(-9,0),P(-9,10)],'B':[P(9,0),P(9,10)]}
    pa,pb=po['A'][0],po['B'][0]; po['a']=pa; po['b']=pb
    return seq(po,[('A',4),('s','a','b',60,0),('B',4),('s','b','a',-60,0)])
def aha(im):
    body,decos=split(im)
    def P(sy,dy,k=0): return comp([tf(d[0],0,dy-k) for d in decos]+[tf(body,sx=2-sy,sy=sy,dy=dy)])
    po={'N':P(1,0),'Q':P(0.88,0),'U':[P(1.06,-34),P(1.06,-34,12)],'u':P(1.06,-34)}
    return seq(po,[('N',2),('Q',2),('s','Q','u',0,-60),('U',4),('s','u','N',0,60),('Q',1),('N',2)])
def fire(im):
    fl=flame_mask(im)
    def P(dx,rot,s): return comp([tf(fl,sx=1+(s-1)/2,sy=s,anchor=(420,800)),tf(im,dx=dx,rot=rot)])
    po={'A':[P(-10,-3,1.0),P(-10,-3,1.07),P(-10,-3,1.03)],'B':[P(10,3,1.06),P(10,3,1.0),P(10,3,1.08)]}
    po['a']=po['A'][0]; po['b']=po['B'][0]
    return seq(po,[('A',3),('s','a','b',50,0),('B',3),('s','b','a',-50,0)])
def sweat(im):
    body,decos=split(im); fr=[]
    for i,dx in enumerate([0,-5,5,-5,5,0,-5,5]):
        fr.append(comp([tf(d[0],0,(i%4)*12) for d in decos]+[tf(body,dx=dx)]))
    return fr
def clap(im):
    body,decos=split(im)
    def P(sy,i): return comp([tf(d[0],0,-6*(i%2)) for j,d in enumerate(decos) if (j+i)%3]+[tf(body,sx=2-sy,sy=sy)])
    po={'C':[P(0.93,0),P(1,1),P(0.93,2),P(1,3),P(0.93,4),P(1,5)],'H':[P(1.02,0),P(1.02,1)]}
    return seq(po,[('C',6),('H',3)])
def run(im):
    body,decos=split(im); fr=[]
    for i,(dy,rot) in enumerate([(0,0),(-18,-3),(0,0),(-18,-3),(0,0),(-18,-3)]):
        fr.append(comp([tf(d[0],-(i%3)*14,0) for d in decos]+[tf(body,dy=dy,rot=rot)]))
    return fr
def shy(im):
    def P(rot,sy): return tf(tf(im,sx=2-sy,sy=sy,anchor=(420,820)),rot=rot,anchor=(420,820))
    po={'A':[P(-5,1),P(-5,0.98)],'B':[P(5,1),P(5,0.98)]}
    po['a']=po['A'][0]; po['b']=po['B'][0]
    return seq(po,[('A',4),('s','a','b',40,0),('B',4),('s','b','a',-40,0)])
LENS={}
JOBS=[('jm_arch_who_f',who),('jm_arch_aha_f',aha),('jm_arch_fire',fire),('jm_arch_sweat_f',sweat),('jm_client_clap',clap),('jm_client_run',run),('jj_client_shy_cat',shy)]
if __name__=='__main__':
    if len(sys.argv)>1: LENS['who']=eval(sys.argv[1])
    os.makedirs(f'{D}/frames',exist_ok=True)
    for name,fn in JOBS:
        im=Image.open(f'{A}/{name}.png').convert('RGBA')
        fr=fn(im)
        for i,f in enumerate(fr): f.save(f'{D}/frames/{name}_{i:02d}.png')
        bg=[Image.alpha_composite(Image.new('RGBA',(S,S),(166,186,206,255)),f).convert('RGB').resize((360,360)) for f in fr]
        bg[0].save(f'{D}/{name}.gif',save_all=True,append_images=bg[1:],duration=100,loop=0)
        print(name,len(fr))
