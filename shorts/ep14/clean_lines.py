# Clean jaggy upscaled cartoon art: smooth flat colours + re-drawn anti-aliased black lines
import sys, numpy as np, cv2
def clean(src, dst, k=4, thr=95, w=28):
    im=cv2.imread(src, cv2.IMREAD_UNCHANGED); alpha=None
    if im.shape[2]==4: alpha=im[:,:,3]; im=im[:,:,:3]
    h,wd=im.shape[:2]
    up=cv2.resize(im,(wd*k,h*k),interpolation=cv2.INTER_CUBIC)
    col=cv2.medianBlur(up,9); col=cv2.bilateralFilter(col,9,40,9)
    g=cv2.cvtColor(up,cv2.COLOR_BGR2GRAY).astype(np.float32)
    g=cv2.GaussianBlur(g,(0,0),k*1.4)
    a=np.clip((thr+w-g)/(2*w),0,1)
    upf=up.astype(np.float32); chroma=cv2.GaussianBlur(upf.max(2)-upf.min(2),(0,0),k)
    a=(a*np.clip((45-chroma)/20,0,1))[...,None]
    ink=np.array([12,12,12],np.float32)
    out=col.astype(np.float32)*(1-a)+ink*a
    out=cv2.resize(out.clip(0,255).astype(np.uint8),(wd,h),interpolation=cv2.INTER_AREA)
    if alpha is not None: out=np.dstack([out,alpha])
    cv2.imwrite(dst,out)
for s,d in zip(sys.argv[1::2],sys.argv[2::2]): clean(s,d)
