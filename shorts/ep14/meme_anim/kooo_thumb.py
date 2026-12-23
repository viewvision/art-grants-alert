# 크으으으오오오 (client) + architect thumbs-up loops. Character fixed; caption / sparkles animate.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
FD=sys.argv[1]; S=840
def cut(p):
    a=np.array(Image.open(p).convert('RGB')).astype(int); white=(a.min(2)>238)
    lab,_=ndimage.label(white); bgl=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(bgl)); al=np.where(bg,0,255).astype(np.uint8)
    im=Image.fromarray(a.astype(np.uint8)).convert('RGBA'); im.putalpha(Image.fromarray(al)); return im.resize((S,S),Image.LANCZOS)
def save(name,frames,dur):
    import os; os.makedirs(f'meme_anim/frames_fx/{name}',exist_ok=True)
    for i,f in enumerate(frames): f.save(f'meme_anim/frames_fx/{name}/{i:02d}.png')
    W=Image.new('RGBA',(S,S),(255,255,255,255))
    g=[Image.alpha_composite(W,f).convert('RGB').resize((420,420)) for f in frames]
    g[0].save(f'gen/v1223/{name}.gif',save_all=True,append_images=g[1:],duration=dur,loop=0)
F=ImageFont.truetype(f'{FD}/Pretendard-Black.otf',118); PUR=(120,30,95,255)
def caption(img,txt,y,jit):
    d=ImageDraw.Draw(img); w=d.textlength(txt,font=F); x=(S-w)/2+jit[0]
    d.text((x,y+jit[1]),txt,font=F,fill=(255,255,255,255),stroke_width=14,stroke_fill=PUR)
# 1) kooo
k0=cut('gen/v1223/kooo_raw.png').resize((int(S*0.86),int(S*0.86)),Image.LANCZOS); k=Image.new('RGBA',(S,S),(0,0,0,0)); k.alpha_composite(k0,((S-k0.width)//2,0)); fr=[]
seq=['크','크으','크으으','크으으으','크으으으','크으으으 오','크으으으 오오','크으으으 오오오','크으으으 오오오','크으으으 오오오']
rng=np.random.default_rng(3)
for i,t in enumerate(seq):
    f=k.copy(); j=(int(rng.integers(-5,6)),int(rng.integers(-5,6)))
    if '오' in t:
        a,b=t.split(' '); caption(f,a,585,j); caption(f,b,700,(-j[0],j[1]))
    else: caption(f,t,585,j)
    fr.append(f)
save('kooo',fr,120)
# 2) architect thumbs-up: sparkle/ray layer blinks, thumb bob 2 frames
a=cut('gen/v1223/archthumb_raw.png'); arr=np.array(a)
yel=(arr[...,0]>220)&(arr[...,1]>170)&(arr[...,2]<90)
lab,n=ndimage.label(yel); sz=ndimage.sum(yel,lab,range(1,n+1)); body=np.argmax(sz)+1
cy=ndimage.center_of_mass(yel,lab,range(1,n+1)); keep=[i+1 for i,(y,x) in enumerate(cy) if y<S*0.40 and sz[i]<S*S*0.02]; spark=np.isin(lab,keep)
sp=arr.copy(); sp[...,3]=np.where(ndimage.binary_dilation(spark,iterations=3),arr[...,3],0)
base=arr.copy(); m=ndimage.binary_dilation(spark,iterations=3); base[m]=[255,255,255,0]
B=Image.fromarray(base); SP=Image.fromarray(sp); fr=[]
for i in range(8):
    f=Image.new('RGBA',(S,S),(0,0,0,0)); f.alpha_composite(B)
    on=i%4<2; sc=1.0 if on else 0.8
    s2=SP.resize((int(S*sc),int(S*sc))); off=(S-s2.width)//2
    if on or i%2==0: f.alpha_composite(s2,(off-(0 if on else 40),off-(0 if on else 40)))
    fr.append(f)
save('arch_thumb',fr,130)
