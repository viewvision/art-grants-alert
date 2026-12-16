# export AE assets: square chest-up 짤 (840px, rounded white card), avatars, exterior
import sys,importlib.util,os
from PIL import Image, ImageDraw
sys.argv=['x',sys.argv[1],'sb_src','/tmp/_sbx']
src=open('storyboard.py').read(); src=src[:src.index("# --- cards")]
g={}; exec(compile(src,'sb','exec'),g)
out='ae_assets'
for n,f in [('jj_arch_scratch','zz_arch_scratch.png'),('jj_arch_aha','zz_arch_aha.png'),('jj_arch_sweat','zz_arch_sweat.png'),('jj_arch_fist','arch_fist.png'),
            ('jj_client_shy','client_shy.png'),('jj_client_shy_cat','zz_client_shy_cat.png'),('jj_client_thumbs','zz_client_thumbs.png'),('jj_client_run','zz_client_run.png')]:
    _im=Image.open('sb_src/'+f); c=(_im.convert('RGB').resize((840,840),Image.LANCZOS) if _im.width==_im.height else g['chest_box'](f,840,840)).convert('RGBA')
    m=Image.new('L',(840,840),0); ImageDraw.Draw(m).rounded_rectangle((0,0,839,839),60,fill=255); c.putalpha(m)
    ImageDraw.Draw(c).rounded_rectangle((0,0,839,839),60,outline=(215,220,228,255),width=5)
    c.save(f'{out}/{n}.png')
g['AV_CLIENT'].save(f'{out}/avatar_client.png')
e=Image.open('sb_src/exterior.png').convert('RGB'); e.save(f'{out}/exterior.png')
s=min(e.size); g['circ'](e.crop(((e.width-s)//2,(e.height-s)//2,(e.width+s)//2,(e.height+s)//2)),192).save(f'{out}/avatar_exterior.png')
g['chest_box']('expert.png',1080,1380,chest=0.36,pad=60,maxw_ratio=1.0).save(f'{out}/vc_expert_still.png')
for n,f in [('vc_arch_neutral','arch_neutral.png'),('vc_arch_aha','zz_arch_aha.png')]:
    g['chest_box'](f,1080,1380,chest=0.36,pad=60,maxw_ratio=1.0).save(f'{out}/{n}.png')
Image.open('sb_src/money.png').save(f'{out}/recall_money.png')
print(os.listdir(out))
