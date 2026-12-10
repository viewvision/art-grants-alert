#!/usr/bin/env python3
# alpha_key.py in(.mp4|.png) out(.mov|.png) : transparent white background, keep interior whites (shirt)
import sys,subprocess,numpy as np
from scipy import ndimage
def key(f):
    f=f.astype(np.float32); mn=f.min(2); H,W=mn.shape
    cand=mn>228
    lab,n=ndimage.label(cand)
    bg=np.zeros_like(cand)
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    # face: skin pixels
    r,g,b=f[...,0],f[...,1],f[...,2]
    skin=(r>200)&(g>160)&(b>130)&(r-b>25)&(r-b<90)
    sl,sn=ndimage.label(skin)
    face=None
    if sn:
        sizes=ndimage.sum(skin,sl,range(1,sn+1)); objs=ndimage.find_objects(sl)
        cands=[(objs[k][0].start,k) for k in range(sn) if sizes[k]>3000]
        if cands: face=objs[min(cands)[1]]
    shirt=np.zeros_like(cand)
    for k,s in enumerate(ndimage.find_objects(lab),1):
        comp=lab[s]==k; area=comp.sum()
        if k in border: bg[s]|=comp; continue
        if area<300: continue
        if face is not None:
            fy0,fy1=face[0].start,face[0].stop; fx0,fx1=face[1].start,face[1].stop
            if fy1-40<=s[0].start<=fy1+120 and s[1].start>=fx0-60 and s[1].stop<=fx1+60:
                shirt[s]|=comp; continue
        bg[s]|=comp
    shirt=ndimage.binary_fill_holes(shirt)
    f[shirt&(mn>110)]=255
    if face is not None:
        fm=np.zeros_like(cand); fm[face]=skin[face]
        tone=np.median(f[fm],axis=0)
        pale=(r>195)&(g>165)&(b>145)&~bg&~shirt&~ndimage.binary_dilation(bg,iterations=2)
        f[pale]=tone
    # soft edge: pixels near bg get alpha from darkness, colour black
    near=ndimage.binary_dilation(bg,iterations=2)&~bg
    a=np.ones((H,W),np.float32); a[bg]=0
    l=f.mean(2)
    a[near]=np.clip(1-l[near]/255.0,0,1)**0.8
    out=f.copy(); out[near]=0
    return np.dstack([out,a*255]).clip(0,255).astype(np.uint8)
src,dst=sys.argv[1],sys.argv[2]
if src.endswith('.png'):
    from PIL import Image
    Image.fromarray(key(np.asarray(Image.open(src).convert('RGB'))),'RGBA').save(dst); sys.exit()
info=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(',')
W,H,fps=int(info[0]),int(info[1]),info[2]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',fps,'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le','-c:a','pcm_s16le',dst],stdin=subprocess.PIPE)
for f in fr: enc.stdin.write(key(f).tobytes())
enc.stdin.close(); enc.wait()
