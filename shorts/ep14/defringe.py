# Remove white halo on cut-out edges: near transparency, fade out light (whitish) pixels
import sys, numpy as np
from PIL import Image
from scipy import ndimage
for f in sys.argv[1:]:
    a=np.array(Image.open(f).convert('RGBA')).astype(np.float32)
    trans=a[:,:,3]<20
    near=ndimage.binary_dilation(trans,iterations=6)
    lum=a[:,:,:3].min(2)
    k=np.clip((225-lum)/90,0,1)
    a[:,:,3]=np.where(near,a[:,:,3]*k,a[:,:,3])
    # darken remaining semi-light rim towards outline ink
    Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(f)
    print(f)
