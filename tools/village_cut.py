"""村子新美术（Village-Final 包）离线切图：去绿底、裁边，输出 sprites/village/*.webp。
游戏里不能 getImageData，所以包里运行时做的 split / 降饱和都搬到这里。
用法: python3 tools/village_cut.py <包的 web 目录>"""
import sys,os
import numpy as np
from PIL import Image
src=sys.argv[1];out='sprites/village'
os.makedirs(out,exist_ok=True)
def split(fn,n,m,names,tone=None):
    im=np.array(Image.open(os.path.join(src,fn)).convert('RGB')).astype(int)
    H,W=im.shape[:2]
    for k,name in enumerate(names):
        x0=round(k%n*W/n);y0=round(k//n*H/m);w=W//n;h=H//m
        a=im[y0:y0+h,x0:x0+w].copy()
        ex=a[...,1]-np.maximum(a[...,0],a[...,2])
        al=np.where(ex>36,0,255)
        a[...,1]=np.where((ex>0)&(ex<=36),a[...,1]-ex,a[...,1])
        al[:3]=0;al[-3:]=0;al[:,:3]=0;al[:,-3:]=0
        ys,xs=np.where(al>0)
        a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];al=al[ys.min():ys.max()+1,xs.min():xs.max()+1]
        if tone:
            s,b=tone
            g=(a*[.2126,.7152,.0722]).sum(-1,keepdims=True)
            a=np.clip((g+(a-g)*s)*b,0,255)
        o=np.dstack([a,al]).astype(np.uint8)
        Image.fromarray(o,'RGBA').save(f'{out}/{name}.webp','WEBP',quality=90,alpha_quality=100,method=6)
split('homes.png',3,2,['smithy','pharmacy','granary','house_burnt','house_ok','home2'])
split('obj.png',4,4,['tree','bare','cart','well','barrels','fence','board','rack','bonfire','fire','tp','rocks','wall','post','sign','grave'])
split('scatter.png',4,3,['scatter%d'%k for k in range(12)])
split('forest.webp',3,2,['oak%d'%k for k in range(6)],tone=(.64,.76))
Image.open(os.path.join(src,'pit.png')).save(f'{out}/pit.webp','WEBP',quality=90,alpha_quality=100,method=6)
# 地面：只要村子那块（墙内，外扩 2 格），按 P(i,j)=((i-j)*64,(i+j)*32)，包里整图偏移 (-5376,0)
b=Image.open(os.path.join(src,'baked.webp'))
X0=(8-78)*64+5376;X1=(36-47)*64+5376;Y0=(8+47)*32;Y1=(36+78)*32
b.crop((X0,Y0,X1,Y1)).save(f'{out}/ground.webp','WEBP',quality=88,method=6)
print('ground origin',X0-5376,Y0,'size',X1-X0,Y1-Y0)
