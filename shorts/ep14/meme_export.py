# selected meme 짤 -> 840 transparent PNG, full frame (keeps framing so swaps line up)
import sys
from PIL import Image
for src,dst in [('who_2','jm_arch_who'),('aha_m','jm_arch_aha'),('fire_2','jm_arch_fire'),('sweat_2','jm_arch_sweat'),('clap_2','jm_client_clap'),('run_1','jm_client_run')]:
    try: im=Image.open(f'gen/meme/{src}_cut.png') if src!='aha_m' else Image.open(sys.argv[1])
    except Exception as e: print('skip',src,e); continue
    im.resize((840,840),Image.LANCZOS).save(f'ae_assets/{dst}.png'); print(dst)
