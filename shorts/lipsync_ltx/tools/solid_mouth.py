#!/usr/bin/env python3
# solid_mouth.py in.mp4 out.mp4 : fill small white/gray specks enclosed inside the dark mouth (teeth) with black
import sys,subprocess,numpy as np
from scipy import ndimage
src,dst=sys.argv[1],sys.argv[2]
W,H=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(','))
fps=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',src]).decode().strip()
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',fps,'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
n=0;fixed=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    r,g,bb=[f[...,i].astype(int) for i in range(3)]
    yellow=(r>180)&(g>140)&(bb<110)
    ys=np.where(yellow.any(1))[0]
    if len(ys):
        top,bot=ys[0],ys[-1]; headbot=top+int((bot-top)*0.25)
        dark=f.max(2)<70
        light=(f.min(2)>110)&~yellow
        lab,k=ndimage.label(light)
        if k:
            sl=ndimage.find_objects(lab)
            for i,s in enumerate(sl,1):
                if s is None: continue
                y0,y1=s[0].start,s[0].stop; x0,x1=s[1].start,s[1].stop
                if y0<=0 or x0<=0 or y1>=H or x1>=W or y0<top or y1>headbot: continue
                m=lab[s]==i; a=m.sum()
                if a<4 or a>2500: continue
                pad=6; Y0,Y1,X0,X1=max(y0-pad,0),min(y1+pad,H),max(x0-pad,0),min(x1+pad,W)
                mm=np.zeros((Y1-Y0,X1-X0),bool); mm[y0-Y0:y1-Y0,x0-X0:x1-X0]=m
                ring=ndimage.binary_dilation(mm,iterations=4)&~mm
                if dark[Y0:Y1,X0:X1][ring].mean()<(0.6 if a<300 else 0.85): continue
                paint=ndimage.binary_dilation(mm,iterations=2)
                f[Y0:Y1,X0:X1][paint]=f[Y0:Y1,X0:X1][ring&dark[Y0:Y1,X0:X1]].mean(0).astype(np.uint8) if (ring&dark[Y0:Y1,X0:X1]).any() else 0
                fixed+=1
    enc.stdin.write(f.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n,'specks filled',fixed)
