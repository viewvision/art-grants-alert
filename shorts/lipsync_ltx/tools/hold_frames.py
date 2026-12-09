#!/usr/bin/env python3
# hold_frames.py in.mp4 out.mp4 "65-67:64" ... : replace frame ranges with a held source frame (audio kept)
import sys,subprocess,numpy as np
src,dst,specs=sys.argv[1],sys.argv[2],sys.argv[3:]
rep={}
for s in specs:
    r,k=s.split(':'); a,b=map(int,r.split('-'))
    for n in range(a,b+1): rep[n]=int(k)
W,H=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(','))
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
keep={}; n=0; sz=W*H*3
while True:
    b=dec.stdout.read(sz)
    if len(b)<sz: break
    if n in rep.values(): keep[n]=b
    enc.stdin.write(keep[rep[n]] if n in rep else b); n+=1
enc.stdin.close(); enc.wait(); dec.wait()
