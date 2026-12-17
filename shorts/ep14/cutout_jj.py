# 짤 cut-outs: remove white background (border-connected), no card, fill 840x840 canvas
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
sys.argv=['x',sys.argv[1],'sb_src','/tmp/_sbx']
src=open('storyboard.py').read(); src=src[:src.index("# --- cards")]
g={}; exec(compile(src,'sb','exec'),g)
S=840
def cut(im):
    a=np.asarray(im.convert('RGB')).astype(int)
    white=(a.min(axis=2)>228)
    lab,n=ndimage.label(white)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(edge))
    fg=~ndimage.binary_opening(bg,iterations=1)
    alpha=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    o=im.convert('RGBA'); o.putalpha(alpha); return o
for n,f in [('jj_arch_scratch','zz_arch_scratch.png'),('jj_arch_aha','zz_arch_aha.png'),('jj_arch_sweat','zz_arch_sweat.png'),('jj_arch_fist','arch_fist.png'),
            ('jj_client_shy','client_shy.png'),('jj_client_shy_cat','zz_client_shy_cat.png'),('jj_client_thumbs','zz_client_thumbs.png'),('jj_client_run','zz_client_run.png')]:
    _im=Image.open('sb_src/'+f)
    base=_im.convert('RGB').resize((1680,1680),Image.LANCZOS) if _im.width==_im.height else g['chest_box'](f,1680,1680)
    c=cut(base); bb=c.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox(); c=c.crop(bb)
    s=min(S/c.width,S/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
    out=Image.new('RGBA',(S,S),(0,0,0,0)); out.paste(c,((S-c.width)//2,S-c.height),c)
    out.save(f'ae_assets/jc_{n[3:]}.png'); print(n,bb,c.size)
