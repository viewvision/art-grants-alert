#!/usr/bin/env python3
# client_mouth.py in out : clean client mouth (purple/grey interior -> black) and fill small pale holes between fists with skin
import sys,subprocess,numpy as np
from scipy import ndimage
src,out=sys.argv[1],sys.argv[2]
W,H=1080,1920
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
SK=None
for i,f in enumerate(fr):
    x0,x1,y0,y1=560,760,820,1010
    sub=f[y0:y1,x0:x1].astype(int); r,g,b=sub[...,0],sub[...,1],sub[...,2]
    skin=(r>180)&(g>140)&(b>120)&(r-b>25)&(r-b<90)
    if skin.sum()<2000: continue
    sk=np.median(sub[skin],axis=0)
    dark=sub.max(2)<90
    # mouth: tinted mid tones (purple/red/grey) enclosed by dark outline -> black
    mid=(~skin)&(~dark)&(sub.min(2)<200)&((r-g>20)|(np.abs(r-b)<25))&(sub.max(2)<200)
    lab,n=ndimage.label(mid)
    for k in range(1,n+1):
        m=lab==k
        if m.sum()>800: continue
        ring=ndimage.binary_dilation(m,iterations=3)&~m
        if (dark|(sub.min(2)>215))[ring].mean()>0.6: sub[m]=[25,20,20]
    # pale holes (between fists / hand) fully enclosed by dark, not white teeth of mouth region (y<900)
    pale=(sub.min(2)>200)&~skin
    lab,n=ndimage.label(pale)
    for k in range(1,n+1):
        m=lab==k; ys,xs=np.nonzero(m)
        if m.sum()>600 or ys.mean()<90: continue   # keep teeth (upper part of crop)
        ring=ndimage.binary_dilation(m,iterations=3)&~m
        if (dark|skin)[ring].mean()>0.9: sub[m]=sk
    # light specks trapped inside the outline between the fists -> outline colour
    bx=sub[910-y0:965-y0,615-x0:680-x0]; dk=bx.max(2)<90
    lab,n=ndimage.label(~dk)
    for k in range(1,n+1):
        m=lab==k
        if m.sum()>120: continue
        ring=ndimage.binary_dilation(m,iterations=2)&~m
        if dk[ring].mean()>0.75: bx[m]=[12,6,4]
    f[y0:y1,x0:x1]=np.clip(sub,0,255).astype(np.uint8)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait()
