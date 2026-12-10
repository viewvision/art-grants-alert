#!/usr/bin/env python3
# match_yellow.py in out [--replace dst:src,...] : shift character yellow to (255,201,1) per frame
import sys,subprocess,numpy as np
T=np.array([255,201,1],float)
src,dst=sys.argv[1],sys.argv[2]
rep={}
if len(sys.argv)>3:
    for p in sys.argv[3].split(','):
        a,b=p.split(':');rep[int(a)]=int(b)
def fix(f):
    f=f.astype(float);r,g,b=f[...,0],f[...,1],f[...,2]
    m=(r>150)&(g>110)&(b<110)&(r-b>100)
    if m.sum()<500: return f.astype(np.uint8)
    d=T-np.median(f[m],axis=0)
    w=np.clip((r-b-60)/80,0,1)*(r>110)
    return np.clip(f+w[...,None]*d,0,255).astype(np.uint8)
if src.endswith('.png'):
    from PIL import Image
    Image.fromarray(fix(np.asarray(Image.open(src).convert('RGB')))).save(dst);sys.exit()
W,H=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(','))
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
for a,b in rep.items(): fr[a]=fr[b]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
for f in fr: enc.stdin.write(fix(f).tobytes())
enc.stdin.close();enc.wait()
