# 主角披风改墨蓝：低饱和的暗灰像素（披风、部分裤子）按亮度映射到墨蓝色带，亮部压到 6 成（去掉发白的光影）
# 用法：python3 tools/cape_color.py hbig hbigrun hbigmv   （在 hero_big.py 之后跑，再打图集）
import sys,glob,numpy as np
from PIL import Image
DARK,LIGHT,COMP=(18,22,38),(70,84,120),.6
for k in sys.argv[1:]:
    for p in glob.glob(f'sprites/kg/{k}/*.png'):
        a=np.array(Image.open(p).convert('RGBA')).astype(float);r,g,b=a[...,0],a[...,1],a[...,2]
        m=(a[...,3]>0)&(abs(r-g)<18)&(abs(b-g)<22)&(a[...,:3].mean(-1)<120)
        t=np.clip((a[...,:3].mean(-1)-20)/90,0,1)*COMP
        a[m,:3]=np.array(DARK)*(1-t[m][:,None])+np.array(LIGHT)*t[m][:,None]
        Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p)
    print(k)
