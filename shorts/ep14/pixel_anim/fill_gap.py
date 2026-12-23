# Fill black gaps between body and held plan with body yellow (per row, between body and paper)
import glob, numpy as np
from PIL import Image
YEL=np.array([253,202,1])
for f in sorted(glob.glob('pixel_anim/plan_frames/plan_*.png')):
    a=np.array(Image.open(f).convert('RGB')).astype(int); H,W=a.shape[:2]
    navy=(a[:,:,2]>60)&(a[:,:,0]<70)&(a[:,:,1]<80)
    white=a.min(2)>225; blk=a.sum(2)<60
    yel=(a[:,:,0]>180)&(a[:,:,1]>120)&(a[:,:,2]<90)
    ys,xs=np.where(white[:, W//2:]); xs=xs+W//2
    sel=ys>H*0.45; ys,xs=ys[sel],xs[sel]
    for y in range(ys.min(),H):
        row=np.where((white|navy)[y,W//3:])[0]
        if len(row)==0: continue
        x1=row[0]+W//3
        yl=np.where(yel[y,W//3:x1])[0]
        if len(yl)==0: continue
        x0=yl[-1]+W//3
        seg=blk[y,x0:x1]
        a[y,x0:x1][seg]=YEL
    Image.fromarray(a.astype('uint8')).save(f)
# second pass: enclosed black pockets (not connected to the outer background) in the lower half -> yellow
from scipy import ndimage
for f in sorted(glob.glob('pixel_anim/plan_frames/plan_*.png')):
    a=np.array(Image.open(f).convert('RGB')).astype(int); H,W=a.shape[:2]
    blk=a.sum(2)<60; lab,n=ndimage.label(blk)
    outer=set(np.unique(np.concatenate([lab[0],lab[:,0],lab[:,-1]])))-{0}
    for i in range(1,n+1):
        if i in outer: continue
        m=lab==i; ys,xs=np.where(m)
        if ys.mean()>H*0.5 and xs.mean()>W*0.58 and m.sum()<4000: a[m]=YEL
    Image.fromarray(a.astype('uint8')).save(f)
# third pass: short black runs bounded on both sides by non-black, right of the face, lower half
for f in sorted(glob.glob('pixel_anim/plan_frames/plan_*.png')):
    a=np.array(Image.open(f).convert('RGB')).astype(int); H,W=a.shape[:2]; blk=a.sum(2)<60
    for y in range(H//2,H):
        x=int(W*0.55)
        while x<W*0.65:
            if blk[y,x] and not blk[y,x-1]:
                e=x
                while e<W and blk[y,e]: e+=1
                if e<W and e-x<40: a[y,x:e]=YEL
                x=e
            else: x+=1
    Image.fromarray(a.astype('uint8')).save(f)
