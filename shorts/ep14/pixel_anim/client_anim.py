# Client (고드림) pixel insert (16px cells) -> GIF-style loop: body bob, sparkles twinkle, bubble float, house hop, phone ping blink
import numpy as np, os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
B=np.array(Image.open(f'{D}/../ae_assets/px_client_dream.png').convert('RGB'))
P=16; H,W=B.shape[:2]
r,c=np.mgrid[0:H,0:W]//P
lit=B.sum(2)>40
sp1=(r>=9)&(r<=12)&(c<=19)
sp2=(r>=20)&(r<=23)&(c<=19)
bubble=(r>=4)&(r<=15)&(c>=33)
ping=(r>=18)&(r<=19)&(c==36)
house=(r>=17)&(r<=23)&(c>=39)
body=lit&~sp1&~sp2&~bubble&~ping&~house
def shifted(mask,dy):
    out=np.zeros_like(B); m=np.roll(mask,dy*P,axis=0); out[m]=np.roll(B,dy*P,axis=0)[m]; return out,m
frames=[]
for f in range(8):
    out=np.zeros_like(B)
    def put(mask,dy=0):
        o,m=shifted(mask,dy); out[m]=o[m]
    put(body,-1 if f%4 in (1,2) else 0)          # gentle bob
    if f%4<2: put(sp1)                              # sparkles alternate
    else: put(sp2)
    put(bubble,-1 if f in (2,3,4,5) else 0)        # bubble floats up/down
    if f%2==0: put(ping)                            # phone ping blinks
    put(house,-1 if f in (1,5) else 0)             # house hops
    frames.append(out)
os.makedirs(f'{D}/client_frames',exist_ok=True)
ims=[Image.fromarray(x) for x in frames]
for i,im in enumerate(ims): im.save(f'{D}/client_frames/client_{i:02d}.png')
sm=[im.resize((480,480),Image.NEAREST) for im in ims]
sm[0].save(f'{D}/client_anim.gif',save_all=True,append_images=sm[1:],duration=130,loop=0)
print(len(ims))
