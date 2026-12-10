#!/usr/bin/env python3
# vpose_still.py in.mp4 out.mp4 base_frame first_frame
# Replace frames >= first_frame with one cleaned, symmetric still of base_frame;
# the O mouth follows each original frame's mouth size, plus a small bounce.
import os,sys,subprocess,numpy as np,cv2
from scipy import ndimage
src,out,BF,FF=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
W,H=1080,1920
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
b=fr[BF].astype(np.float32)
CX=540; HB=(430,650,790,1015)   # head box x0,x1,y0,y1 kept as is
# 1) symmetric body: left side = mirror of right side (outside a centre strip and the head)
m=b.copy()
mir=b[:,::-1].copy()
mir=np.roll(mir,2*CX-(W-1),axis=1)       # mirror about x=CX
L=np.zeros((H,W),bool); L[:, :CX-20]=True
L[HB[2]:HB[3],HB[0]:HB[1]]=False
L[1150:]=False   # legs and feet were already balanced: keep them
m[L]=mir[L]
# 2) clean lines: classify into outline / yellow / white, smooth each class, re-render anti-aliased
mx=m.max(2); dk=(mx<110).astype(np.float32)
yl=(((m[...,0]-m[...,2])>110)&~(mx<110)).astype(np.float32)
wt=1-np.clip(dk+yl,0,1)
P=np.stack([cv2.GaussianBlur(c,(0,0),2.2) for c in (dk,yl,wt)],-1)
P=P**4; P/=P.sum(-1,keepdims=True)+1e-6           # sharpen to crisp but anti-aliased edges
yel=np.median(m[yl>0],axis=0)
cols=np.array([[22,17,12],yel,[255,255,255]],np.float32)
img=(P[...,:,None]*cols[None,None]).sum(2)
mask=(dk+yl)>0; ys,xs=np.nonzero(mask)
# 3) mouth of the still
mb=(495,590,915,1005)
def mouth_area(f):
    s=f[mb[2]:mb[3],mb[0]:mb[1]].astype(int)
    d=s.max(2)<90
    lab,n=ndimage.label(d)
    if n==0: return 0,None
    k=np.argmax(ndimage.sum(d,lab,range(1,n+1)))+1
    mm=lab==k; yy,xx=np.nonzero(mm)
    return mm.sum(),(xx.mean()+mb[0],yy.mean()+mb[2],np.ptp(xx)+1,np.ptp(yy)+1)
a0,g0=mouth_area(fr[BF])
cx,cy,w0,h0=g0
sub=img[mb[2]:mb[3],mb[0]:mb[1]]; d=sub.max(2)<90
lab,n=ndimage.label(d); k=np.argmax(ndimage.sum(d,lab,range(1,n+1)))+1
sub[ndimage.binary_dilation(lab==k,iterations=2)]=yel
still=img.copy()
pass
feet=(CX,float(ys.max()))
prev=still.copy(); cv2.ellipse(prev,(int(cx*4),int(cy*4)),(int(w0/2*4),int(h0/2*4)),0,0,360,(22,17,12),-1,cv2.LINE_AA,shift=2)
cv2.imwrite(out.replace('.mp4','_still.png'),cv2.cvtColor(np.clip(prev,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
for i in range(FF,len(fr)):
    a,g=mouth_area(fr[i]); r=np.clip((a/a0) if a0 else 1,0.35,1.4)
    f=still.copy()
    hh=max(6,h0*r); ww=max(10,w0*min(1.15,max(0.7,np.sqrt(r))))
    cv2.ellipse(f,(int(cx*4),int(cy*4)),(int(ww/2*4),int(hh/2*4)),0,0,360,(22,17,12),-1,cv2.LINE_AA,shift=2)
    t=(i-FF)/24.0
    s=1 if os.environ.get("NOBOUNCE") else 1+0.035*np.exp(-t*3)*np.sin(t*2*np.pi*3)+0.008*np.sin(t*2*np.pi*1.2)
    M=np.float32([[s,0,feet[0]*(1-s)],[0,s,feet[1]*(1-s)]])
    f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(255,255,255))
    fr[i]=np.clip(f,0,255).astype(np.uint8)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait()
