# '누구?' 짤 부위별 애니: 오라(일렁임) / 효과선(깜빡) / 몸(고정) / 고개(턱 축으로 갸웃) / 손(위) / 물음표(따로 흔들)
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
D=os.path.dirname(os.path.abspath(__file__)); G=f'{D}/../gen/who_parts'; S=1024
def cut(path,keep=None):
    a=np.array(Image.open(path).convert('RGB')).astype(int)
    white=(a.min(2)>235)
    lab,_=ndimage.label(white); border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    al=(~bg).astype(np.uint8)*255
    if keep is not None: al[~keep]=0
    return Image.fromarray(np.dstack([a.astype(np.uint8),al]))
src=np.array(Image.open(f'{G}/src.png').convert('RGB')).astype(int)
yy,xx=np.mgrid[0:S,0:S]
neu=cut(f'{G}/neutral.png')
aura_a=np.array(Image.open(f'{G}/aura.png').convert('RGB')).astype(int)
purple=(aura_a[...,2]>100)&(aura_a[...,0]<140)&(aura_a[...,1]<100)
purple=ndimage.binary_opening(purple,iterations=2)
aura=Image.fromarray(np.dstack([np.full((S,S),94,np.uint8),np.full((S,S),66,np.uint8),np.full((S,S),146,np.uint8),(purple*255).astype(np.uint8)]))
# decorations from original: black strokes outside the aura
srcdark=src.sum(2)<200
src_purple=(src[...,2]>100)&(src[...,0]<140)&(src[...,1]<100)
auraz=ndimage.binary_dilation(src_purple|purple,iterations=6)
qmask=srcdark&(yy<250)&(xx>440)&(xx<640)
qmask=ndimage.binary_dilation(qmask,iterations=3)&(src.min(2)<235)
lines=srcdark&~auraz&~ndimage.binary_dilation(qmask,iterations=25)&(yy<520)
lab,n=ndimage.label(lines); sz=ndimage.sum(lines,lab,range(1,n+1)); cm=ndimage.center_of_mass(lines,lab,range(1,n+1))
lines=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>500 and ((cm[i][1]-540)**2+(cm[i][0]-150)**2)>110**2])
print('lines kept',int(lines.sum()))
def layer(mask,rgb=src):
    return Image.fromarray(np.dstack([rgb.astype(np.uint8),(mask*255).astype(np.uint8)]))
lq,nq=ndimage.label(qmask); szq=ndimage.sum(qmask,lq,range(1,nq+1)); keep=[i+1 for i in np.argsort(szq)[::-1][:2]]; qmask=np.isin(lq,keep)
Q=layer(qmask); LN=layer(ndimage.binary_dilation(lines,iterations=1)&(src.sum(2)<300))
na=np.array(neu)
head_m=((xx-509)**2+(yy-468)**2<=232**2)&(yy<640)
arm=(xx>690)&(xx<770)&(yy>380)&(yy<460)
head_m=(head_m|arm)&(na[...,3]>0)
hand_m=(xx>390)&(xx<625)&(yy>600)&(na[...,3]>0)&~((xx-509)**2+(yy-468)**2<=200**2)
HEAD=Image.fromarray(np.where(head_m[...,None],na,0).astype(np.uint8))
HAND=Image.fromarray(np.where(hand_m[...,None],na,0).astype(np.uint8))
bm=(na[...,3]>0)&~(head_m&(yy<600))
BODY=Image.fromarray(np.where(bm[...,None],na,0).astype(np.uint8))
PIV=(509,640)
from scipy.ndimage import map_coordinates
def bend(img,ang,y0=500,y1=670):
    # puppet-style bend: full rotation above y0, fading to none at y1 (no hard cut at the neck)
    a=np.array(img).astype(float); th=np.deg2rad(ang)
    t=np.clip((y1-yy)/(y1-y0),0,1); w=t*t*(3-2*t); th=th*w
    dx=xx-PIV[0]; dy=yy-PIV[1]
    sx=PIV[0]+dx*np.cos(th)-dy*np.sin(th); sy=PIV[1]+dx*np.sin(th)+dy*np.cos(th)
    out=np.stack([map_coordinates(a[...,c],[sy,sx],order=1,cval=0) for c in range(4)],-1)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
def wave(img,ph,amp=6):
    a=np.array(img); out=np.zeros_like(a)
    for y in range(S):
        sh=int(amp*np.sin(y/40+ph)*(1-y/S)); out[y]=np.roll(a[y],sh,0)
    return Image.fromarray(out)
def T(img,rot=0,c=(512,512),s=1,dx=0,dy=0):
    if s!=1:
        w=int(S*s); r=img.resize((w,w),Image.LANCZOS); o=Image.new('RGBA',(S,S)); o.paste(r,(int(c[0]-c[0]*s),int(c[1]-c[1]*s)),r); img=o
    if rot: img=img.rotate(rot,resample=Image.BICUBIC,center=c)
    if dx or dy: o=Image.new('RGBA',(S,S)); o.paste(img,(dx,dy),img); img=o
    return img
def outline(img,w=10):
    a=np.array(img)[...,3]>40; d=ndimage.binary_dilation(a,iterations=w)
    base=Image.fromarray(np.dstack([np.full((S,S,3),255,np.uint8),(d*255).astype(np.uint8)]))
    return Image.alpha_composite(base,img)
def spin(img,ang):
    out=img.copy()
    for cx,cy,r in [(420,476,40),(568,458,44)]:
        patch=img.crop((cx-r,cy-r,cx+r,cy+r)).rotate(ang,resample=Image.BICUBIC)
        m=Image.new('L',(2*r,2*r)); ImageDraw.Draw(m).ellipse((1,1,2*r-1,2*r-1),fill=255)
        out.paste(patch,(cx-r,cy-r),m)
    return out
def cut_all(path):
    im=cut(path); a=np.array(im); w=(a[...,:3].astype(int).min(2)>235); a[w,3]=0; return Image.fromarray(a)
negB=cut_all(f'{G}/poseB_1.png'); neu=cut_all(f'{G}/neutral.png')
def find_lens(img_b,cx,cy,r,rng=70):
    A=np.array(neu.convert('L')).astype(float); B=np.array(img_b.convert('L')).astype(float)
    t=A[cy-r:cy+r,cx-r:cx+r]; best=(1e18,cx,cy)
    for y in range(cy-rng,cy+rng,2):
        for x in range(cx-rng,cx+rng,2):
            w=B[y-r:y+r,x-r:x+r]
            if w.shape!=t.shape: continue
            e=((w-t)**2).sum()
            if e<best[0]: best=(e,x,y)
    return best[1],best[2]
LENS_A=[(420,476,40),(568,458,44)]
LENS_B=[(*find_lens(negB,x,y,r),r) for x,y,r in LENS_A]
print('lensB',LENS_B)
def spinL(img,ang,lens):
    out=img.copy()
    for cx,cy,r in lens:
        patch=img.crop((cx-r,cy-r,cx+r,cy+r)).rotate(ang,resample=Image.BICUBIC)
        m=Image.new('L',(2*r,2*r)); ImageDraw.Draw(m).ellipse((1,1,2*r-1,2*r-1),fill=255)
        out.paste(patch,(cx-r,cy-r),m)
    return out
def smear_lines(a,b):
    A=np.array(a)[...,3]>40; B=np.array(b)[...,3]>40
    na=A&~B; nb=B&~A
    ya,xa=np.where(na); yb,xb=np.where(nb)
    dx,dy=xb.mean()-xa.mean(),yb.mean()-ya.mean(); n=(dx*dx+dy*dy)**.5 or 1; ux,uy=-dx/n,-dy/n
    sh=np.roll(np.roll(B,int(round(-ux*28)),1),int(round(-uy*28)),0)
    edge=nb&B&~sh; ys,xs=np.where(edge)
    L=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(L); rng=np.random.default_rng(3)
    for k in range(5):
        i=rng.integers(len(xs)); x,y=xs[i],ys[i]; Ln=rng.integers(45,80)
        d.line((x+ux*14,y+uy*14,x+ux*(14+Ln),y+uy*(14+Ln)),fill=(25,25,25,255),width=5)
    return L
MB=(466,532,548,600); MC=(507,566)
_n=np.array(neu)[...,:3].astype(int)
_ring=np.r_[_n[MB[1],MB[0]:MB[2]],_n[MB[3]-1,MB[0]:MB[2]],_n[MB[1]:MB[3],MB[0]],_n[MB[1]:MB[3],MB[2]-1]]
YEL=tuple(int(v) for v in np.median(_ring,0))
print('yel',YEL)
def mouth(img,sx,sy):
    out=img.copy(); patch=img.crop(MB); d=ImageDraw.Draw(out)
    oa=np.array(out); reg=oa[MB[1]:MB[3],MB[0]:MB[2]]
    dk=ndimage.binary_dilation(reg[...,:3].astype(int).sum(2)<450,iterations=4)
    reg[dk,:3]=YEL; oa[MB[1]:MB[3],MB[0]:MB[2]]=reg; out=Image.fromarray(oa)
    w,h=patch.size; p2=patch.resize((max(1,int(w*sx)),max(1,int(h*sy))),Image.LANCZOS)
    # only paste the dark stroke so the yellow fill around stays clean
    a=np.array(p2); dark=a[...,:3].astype(int).sum(2)<300; a[...,3]=np.where(dark,255,0).astype(np.uint8)
    out.alpha_composite(Image.fromarray(a),(int(MC[0]-p2.size[0]/2),int(MC[1]-p2.size[1]/2)))
    return out
MOUTH=[(1,1),(0.85,1.35),(0.85,1.35),(1,1),(1.15,0.55),(1.15,0.55),(1,1),(0.85,1.35)]
def keyf(pose,eang,qrot,qs,ph,lk,smear_from=None,mo=(1,1)):
    ch=spinL(neu,eang,LENS_A) if pose=='A' else spinL(negB,eang,LENS_B)
    if pose=='A': ch=mouth(ch,*mo)
    L=[wave(aura,ph), T(LN,s=1.05,c=(512,560)) if lk else LN]
    if smear_from is not None:
        g=np.array(neu if smear_from=='A' else negB); cur=np.array(ch)[...,3]>40
        g[...,3]=np.where(cur,0,(g[...,3]*0.22)).astype(np.uint8); L.append(Image.fromarray(g))
        L.append(smear_lines(neu if smear_from=='A' else negB, ch))
    L+= [ch, T(Q,qrot,(540,240),qs)]
    c=Image.new('RGBA',(S,S))
    for l in L: c=Image.alpha_composite(c,l)
    return outline(c)
def frame2(eang,qrot,qs,ph,lk):
    L=[wave(aura,ph), T(LN,s=1.05,c=(512,560)) if lk else LN, spin(neu,eang), T(Q,qrot,(540,240),qs)]
    c=Image.new('RGBA',(S,S))
    for l in L: c=Image.alpha_composite(c,l)
    return outline(c)
def frame(hrot,qrot,qs,ph,lk,ghost=None,speed=0):
    L=[wave(aura,ph)]
    if lk: L.append(T(LN,s=1.04,c=(512,560)))
    else: L.append(LN)
    if ghost is not None:
        g=np.array(bend(neu,ghost)); g[...,3]=(g[...,3]*0.35).astype(np.uint8); L.append(Image.fromarray(g))
    L.append(bend(neu,hrot)); L.append(T(Q,qrot,(540,240),qs))
    c=Image.new('RGBA',(S,S))
    for l in L: c=Image.alpha_composite(c,l)
    if speed:
        d=ImageDraw.Draw(c); x0=300 if speed>0 else 724
        for k,y in enumerate([330,400,470,540]):
            L_=60+20*(k%2); d.line((x0-speed*(10),y,x0-speed*(10+L_),y),fill=(20,20,20,255),width=7)
    return outline(c)
seq=[]
Qp=[(-14,1.15),(-14,1.0),(-14,1.0),(-14,1.0),(14,1.15),(14,1.0),(14,1.0),(14,1.0)]
for k,(qr,qs) in enumerate(Qp): seq.append(keyf('A',-k*45,qr,qs,k*1.2,k%2,mo=MOUTH[k]))
out=[f.resize((840,840),Image.LANCZOS) for f in seq]
os.makedirs(f'{D}/frames_who',exist_ok=True)
for i,f in enumerate(out): f.save(f'{D}/frames_who/who_{i:02d}.png')
bg=[Image.alpha_composite(Image.new('RGBA',(840,840),(166,186,206,255)),f).convert('RGB').resize((420,420)) for f in out]
bg[0].save(f'{D}/sample_who_parts.gif',save_all=True,append_images=bg[1:],duration=110,loop=0)
c=Image.new('RGB',(4*420,2*420))
for i,b in enumerate(bg): c.paste(b,((i%4)*420,(i//4)*420))
c.save('/tmp/claude-0/-home-user-art-grants-alert/27368d57-c81f-564a-93e3-2f7181252701/scratchpad/whoparts.png')
print(len(out))
