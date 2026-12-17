# Expert pixel insert (16px cells) -> GIF-style loop: walk bob, typing dots, coins hop
import numpy as np, os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
B=np.array(Image.open(f'{D}/../ae_assets/expert_hunt_center.png').convert('RGB'))
P=16
H,W=B.shape[:2]
r,c=np.mgrid[0:H,0:W]//P
bubble=(r<=17)&(c>=31)
coins=(r>=19)&(r<=24)&(c>=39)
body=~bubble&~coins&(B.sum(2)>40)
COINS=[(39,41),(44,46),(49,51)]
def cell(img,j,i,col): img[j*P:(j+1)*P,i*P:(i+1)*P]=col
frames=[]
for f in range(8):
    out=np.zeros_like(B)
    out[bubble|coins]=B[bubble|coins]
    # body bob: up one cell on odd frames
    dy=-P if f%2 else 0
    m=np.zeros_like(body); 
    if dy: m[:dy]=body[-dy:]
    else: m=body
    src=np.roll(B,dy,axis=0)
    out[m]=src[m]
    # typing dots: 0..3 visible
    for i in range(35,43): cell(out,11,i,(255,255,255))
    n=(f//2)%4
    for k in range(n): cell(out,11,36+k*2,(30,30,40))
    # coin hop one at a time
    hop=f%4
    if hop<3:
        c0,c1=COINS[hop]
        reg=B[19*P:25*P,c0*P:(c1+1)*P].copy()
        out[19*P:25*P,c0*P:(c1+1)*P]=0
        out[18*P:24*P,c0*P:(c1+1)*P]=reg
    frames.append(out)
os.makedirs(f'{D}/expert_frames',exist_ok=True)
ims=[Image.fromarray(f) for f in frames]
for i,im in enumerate(ims): im.save(f'{D}/expert_frames/expert_{i:02d}.png')
sm=[im.resize((480,480),Image.NEAREST) for im in ims]
sm[0].save(f'{D}/expert_anim.gif',save_all=True,append_images=sm[1:],duration=120,loop=0)
print(len(ims))
