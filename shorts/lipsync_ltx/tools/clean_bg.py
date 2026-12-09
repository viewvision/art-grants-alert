#!/usr/bin/env python3
# clean_bg.py in.mp4 out.mp4 : turn faint gray background marks (low-saturation light pixels) into pure white
import sys,subprocess,numpy as np
src,dst=sys.argv[1],sys.argv[2]
W,H=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(','))
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
n=W*H*3
while True:
    b=dec.stdout.read(n)
    if len(b)<n: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    mx=f.max(2).astype(int); mn=f.min(2).astype(int)
    m=((mx-mn)<45)&(mn>150)
    f[m]=255
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
