#!/usr/bin/env python3
# o_mouth.py in.mp4 out.mp4 t_start [t_end] : replace the mouth with a round "O" (surprised) mouth from t_start, keeping its opening size per frame
import sys,subprocess,numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw
src,dst,t0=sys.argv[1],sys.argv[2],float(sys.argv[3]); t1=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
W,H=1080,1920; FPS=24
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
face=np.array([253,207,9],np.uint8); n=0
for i,f in enumerate(fr):
    t=i/FPS
    if t<t0 or t>t1: continue
    r,g,b=[f[...,k].astype(int) for k in range(3)]
    yellow=(r>180)&(g>140)&(b<110); ys=np.where(yellow.any(1))[0]
    if not len(ys): continue
    top=ys[0]; hb=top+330
    dark=(f.max(2)<90); dark[:top]=False; dark[hb:]=False
    lab,k=ndimage.label(dark)
    best=None
    for j,s in enumerate(ndimage.find_objects(lab),1):
        m=lab[s]==j; a=m.sum()
        if a<25 or a>3000: continue
        pm=np.pad(m,8); ring=ndimage.binary_dilation(pm,iterations=7)&~ndimage.binary_dilation(pm,iterations=3)
        Y0,X0=s[0].start-8,s[1].start-8
        sub=yellow[max(Y0,0):Y0+ring.shape[0],max(X0,0):X0+ring.shape[1]]
        if sub.shape!=ring.shape: continue
        if sub[ring].mean()<0.9: continue   # must be enclosed by face yellow
        cy,cx=ndimage.center_of_mass(m); cy+=s[0].start; cx+=s[1].start
        if best is None or cy>best[0]: best=(cy,cx,a,s,m)
    if best is None or best[2]<60: continue   # skip tiny eye dots / closed mouth
    cy,cx,a,s,m=best
    mm=np.zeros((H,W),bool); mm[s][m]=True
    f[ndimage.binary_dilation(mm,iterations=4)&~(f.max(2)<90)|mm]=face
    f[ndimage.binary_dilation(mm,iterations=4)]=face
    h=min(max(np.sqrt(4*a/(0.75*np.pi)),18),64); w=h*0.75
    S=4; im=Image.new('L',(int(w*S)+8,int(h*S)+8),0); ImageDraw.Draw(im).ellipse([4,4,4+w*S,4+h*S],fill=255)
    im=np.asarray(im.resize((im.width//S,im.height//S),Image.LANCZOS)).astype(float)/255
    y0=int(cy-im.shape[0]/2); x0=int(cx-im.shape[1]/2)
    reg=f[y0:y0+im.shape[0],x0:x0+im.shape[1]].astype(float)
    f[y0:y0+im.shape[0],x0:x0+im.shape[1]]=(reg*(1-im[...,None])).astype(np.uint8)
    n+=1
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait(); print('mouths replaced',n)
