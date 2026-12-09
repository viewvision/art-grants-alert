#!/usr/bin/env python3
# deglitch.py in.mp4 out.mp4 [--dry] : replace 1-2 frame pose glitches (A-B-A) with previous frame,
# and remove small dark specks not connected to the character. Audio kept.
import sys,subprocess,numpy as np
from scipy import ndimage
src,dst=sys.argv[1],sys.argv[2]; dry='--dry' in sys.argv
W,H=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(','))
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy(); N=len(fr)
sm=[f[::4,::4].mean(2) for f in fr]
d=lambda i,j:int((np.abs(sm[i]-sm[j])>60).sum())
src_of=list(range(N)); n=1
while n<N-1:
    done=False
    for k in (1,2,3):
        a,b=n-1,n+k
        if b>=N: break
        da=min(d(a,n+j) for j in range(k)); db=min(d(b,n+j) for j in range(k)); dab=d(a,b)
        if da>25 and db>25 and dab<0.5*min(da,db):
            print(f"glitch frames {n}-{n+k-1} ({n/24:.2f}s) da={da} db={db} dab={dab} -> hold {a}")
            for j in range(k): src_of[n+j]=src_of[a]
            n+=k; done=True; break
    if not done: n+=1
out=[]
specks=0
for i in range(N):
    f=fr[src_of[i]].copy()
    dark=f.max(2)<200
    lab,nl=ndimage.label(ndimage.binary_dilation(f.min(2)<235,iterations=2))
    if nl>1:
        sizes=ndimage.sum(np.ones_like(lab),lab,range(1,nl+1))
        for li,s in enumerate(sizes,1):
            if s<1500: f[lab==li]=255; specks+=1
    out.append(f)
print("speck components removed:",specks)
if dry: sys.exit()
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
for f in out: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()
