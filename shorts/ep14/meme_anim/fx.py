# 짤 GIF: 캐릭터 고정, 주변 요소 + 눈만 움직임
import numpy as np, os, cv2
from PIL import Image, ImageDraw
from scipy import ndimage
D=os.path.dirname(os.path.abspath(__file__)); A=f'{D}/../ae_assets'; S=1024
yy,xx=np.mgrid[0:S,0:S]
def load(n): return Image.open(f'{A}/{n}.png').convert('RGBA').resize((S,S),Image.LANCZOS)
def arr(im): return np.array(im).astype(int)
def box(b): x0,y0,x1,y1=[int(v*1.6) for v in b]; return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
def inpaint(im,mask,r=6):
    a=np.array(im); m=(ndimage.binary_dilation(mask,iterations=3)*255).astype(np.uint8)
    rgb=cv2.inpaint(np.ascontiguousarray(a[...,:3]),m,r,cv2.INPAINT_TELEA)
    al=cv2.inpaint(np.ascontiguousarray(a[...,3]),m,r,cv2.INPAINT_TELEA)
    return Image.fromarray(np.dstack([rgb,al]))
def sprite(im,mask):
    a=np.array(im).copy(); a[...,3]=np.where(mask,a[...,3],0); return Image.fromarray(a)
def T(img,dx=0,dy=0,s=1,sy=None,c=(512,512),rot=0):
    sy=s if sy is None else sy
    if s!=1 or sy!=1:
        w,h=max(1,int(S*s)),max(1,int(S*sy)); r=img.resize((w,h),Image.LANCZOS)
        o=Image.new('RGBA',(S,S)); o.paste(r,(int(c[0]-c[0]*s),int(c[1]-c[1]*sy)),r); img=o
    if rot: img=img.rotate(rot,resample=Image.BICUBIC,center=c)
    if dx or dy: o=Image.new('RGBA',(S,S)); o.paste(img,(int(dx),int(dy)),img); img=o
    return img
def wave(img,ph,amp=5):
    a=np.array(img); out=np.zeros_like(a)
    for y in range(0,S):
        out[y]=np.roll(a[y],int(amp*np.sin(y/38+ph)),0)
    return Image.fromarray(out)
def stack(L):
    c=Image.new('RGBA',(S,S))
    for l in L: c=Image.alpha_composite(c,l)
    return c
def disc(img,cx,cy,r,s=1,dy=0,rot=0):
    cx,cy,r=int(cx*1.6),int(cy*1.6),int(r*1.6)
    p=img.crop((cx-r,cy-r,cx+r,cy+r))
    if s!=1:
        w=int(2*r*s); q=p.resize((w,w),Image.LANCZOS); p2=Image.new('RGBA',(2*r,2*r)); p2.paste(p,(0,0)); p2.paste(q,(r-w//2,r-w//2),q); p=p2
    if rot: p=p.rotate(rot,resample=Image.BICUBIC)
    if dy: p2=p.copy(); p2.paste(p,(0,dy)); p=p2
    m=Image.new('L',(2*r,2*r)); ImageDraw.Draw(m).ellipse((2,2,2*r-2,2*r-2),fill=255)
    out=img.copy(); out.paste(p,(cx-r,cy-r),m); return out
def components(im):
    a=np.array(im)[...,3]>20
    lab,n=ndimage.label(ndimage.binary_dilation(a,iterations=2))
    sz=ndimage.sum(a,lab,range(1,n+1)); main=1+int(np.argmax(sz))
    return lab,n,main
def save(name,frames,dur=110):
    frames=[strip_rim(f) for f in frames]
    out=[f.resize((840,840),Image.LANCZOS) for f in frames]
    os.makedirs(f'{D}/frames_fx/{name}',exist_ok=True)
    for i,f in enumerate(out): f.save(f'{D}/frames_fx/{name}/{i:02d}.png')
    bg=[Image.alpha_composite(Image.new('RGBA',(840,840),(166,186,206,255)),f).convert('RGB').resize((420,420)) for f in out]
    bg[0].save(f'{D}/fx_{name}.gif',save_all=True,append_images=bg[1:],duration=dur,loop=0)
    return bg
def white(a): return (a[...,:3].min(2)>222)&(a[...,3]>40)
def with_rim(im,m,r=12):
    a=arr(im); return ndimage.binary_dilation(m,iterations=r)&(m|white(a))
def remove(im,deco,r=12):
    a=arr(im); M=with_rim(im,deco,r)|(ndimage.binary_dilation(deco,iterations=r)&(a[...,3]<60))
    M=ndimage.binary_dilation(M,iterations=2)
    m8=(M*255).astype(np.uint8); n=np.array(im)
    rgb=cv2.inpaint(np.ascontiguousarray(n[...,:3]),m8,7,cv2.INPAINT_TELEA)
    al=cv2.inpaint(np.ascontiguousarray(n[...,3]),m8,7,cv2.INPAINT_TELEA)
    al=np.where(M&(al<150),0,np.where(M,255,al)).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb,al])), sprite(im,with_rim(im,deco,r))
def peel_bg(im,colmask,rim=14):
    """split a background shape (aura/flame) out: returns (char_without_bg, bg_layer_with_own_rim)"""
    a=arr(im); n=np.array(im)
    region=ndimage.binary_fill_holes(ndimage.binary_closing(colmask,iterations=4))
    other=(a[...,3]>60)&~colmask&~white(a)
    rimpx=white(a)&ndimage.binary_dilation(colmask,iterations=rim)&~ndimage.binary_dilation(other&~region,iterations=4)
    cut=(colmask|rimpx)
    cn=n.copy(); cn[...,3]=np.where(cut,0,cn[...,3])
    hole=(region&~colmask)
    rgb=cv2.inpaint(np.ascontiguousarray(n[...,:3]),(hole*255).astype(np.uint8),9,cv2.INPAINT_TELEA)
    bg=np.dstack([rgb,(region*255).astype(np.uint8)])
    ring=ndimage.binary_dilation(region,iterations=10)&~region
    bg[ring]=[255,255,255,255]
    return Image.fromarray(cn),Image.fromarray(bg)
def cut_white(path):
    a=np.array(Image.open(path).convert('RGB').resize((S,S),Image.LANCZOS)).astype(int)
    w=a.min(2)>232
    lab,_=ndimage.label(w); border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    return Image.fromarray(np.dstack([a.astype(np.uint8),((~bg)*255).astype(np.uint8)]))
def solid(path,color):
    a=np.array(Image.open(path).convert('RGB').resize((S,S),Image.LANCZOS)).astype(int)
    m=a.min(2)<225; m=ndimage.binary_opening(ndimage.binary_fill_holes(m),iterations=2)
    out=np.zeros((S,S,4),np.uint8); out[m,:3]=color; out[m,3]=255; return Image.fromarray(out)
def outline(img,w=10):
    a=np.array(img)[...,3]>40; d=ndimage.binary_dilation(a,iterations=w)
    base=Image.fromarray(np.dstack([np.full((S,S,3),255,np.uint8),(d*255).astype(np.uint8)]))
    return Image.alpha_composite(base,img)
def strip_rim(img):
    # drop the white/light-gray sticker rim connected to the transparent outside
    a=np.array(img); A=a[...,3]
    light=(a[...,:3].min(2)>170)&(np.ptp(a[...,:3].astype(int),axis=2)<40)
    out=A<40
    reg=light|out
    lab,_=ndimage.label(reg); keep=np.unique(lab[out&(lab>0)])
    rim=np.isin(lab,keep)&light
    rim=ndimage.binary_dilation(rim,iterations=1)&(a[...,:3].min(2)>140)
    a=a.copy(); a[rim,3]=0
    return Image.fromarray(a)
