#!/usr/bin/env python3
# armpit.py in out f0 f1 : connect broken outline ends (armpit gaps) on frames f0..f1
import sys,subprocess,numpy as np,cv2
from skimage.morphology import skeletonize
src,dst,f0,f1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
W,H=1080,1920
import os; XMIN=int(os.environ.get("XMIN",0)); XMAX=int(os.environ.get("XMAX",1080))
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
log=[]
for i in range(f0,min(f1+1,len(fr))):
    f=fr[i]; d=f.max(2)<110
    sk=skeletonize(d); k=cv2.filter2D(sk.astype(np.uint8),-1,np.ones((3,3),np.float32))
    ep=[tuple(p) for p in np.argwhere(sk&(k==2)) if 940<p[0]<1100 and XMIN<p[1]<XMAX]
    yel=cv2.dilate(((f[...,0]>180)&(f[...,2]<120)).astype(np.uint8),np.ones((9,9),np.uint8))>0
    used=set();
    for a in range(len(ep)):
        best=None
        for b in range(len(ep)):
            if a==b or b in used or a in used: continue
            (y0,x0),(y1,x1)=ep[a],ep[b]; dist=np.hypot(y1-y0,x1-x0)
            if not (12<dist<80): continue
            n=int(dist); ys=np.linspace(y0,y1,n).astype(int); xs=np.linspace(x0,x1,n).astype(int)
            m=slice(n//4,3*n//4)
            if yel[ys[m],xs[m]].mean()<0.97 or d[ys[m],xs[m]].mean()>0.3: continue
            if best is None or dist<best[0]: best=(dist,b)
        if best:
            b=best[1]; used|={a,b}
            cv2.line(f,(int(ep[a][1]),int(ep[a][0])),(int(ep[b][1]),int(ep[b][0])),(15,12,8),11,cv2.LINE_AA)
            log.append((i,ep[a],ep[b],round(best[0])))
for l in log: print(l)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait()
