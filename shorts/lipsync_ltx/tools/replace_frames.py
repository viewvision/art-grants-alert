#!/usr/bin/env python3
# replace_frames.py in.mp4 out.mp4 dst:src [dst:src ...]  -- copy whole frames (keeps audio)
import sys,subprocess,numpy as np
src,out=sys.argv[1],sys.argv[2]; mp={int(a.split(':')[0]):int(a.split(':')[1]) for a in sys.argv[3:]}
W,H=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(','))
fps=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
orig=fr.copy()
for d,s in mp.items(): fr[d]=orig[s]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',fps,'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
enc.stdin.write(fr.tobytes()); enc.stdin.close(); enc.wait()
