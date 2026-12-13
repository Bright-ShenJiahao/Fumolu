"""把新怪帧的亮度/饱和度对齐到参考怪（默认力士 yb_li2）。只调颜色，不缩放。
用法: python3 tools/mon_tone.py yb_nong2 [参考key]   （从 sprites/kg/<key>/ 读取，原地改写；首次会备份到 <key>_raw）"""
import sys,os,shutil,glob
import numpy as np
from PIL import Image
key=sys.argv[1]
ref=sys.argv[2] if len(sys.argv)>2 else 'yb_li2'
d=f'sprites/kg/{key}'
raw=d+'_raw'
if not os.path.isdir(raw):
    shutil.copytree(d,raw)
def stats(fs):
    L=[];S=[]
    for f in fs:
        a=np.array(Image.open(f).convert('RGBA')).astype(float)
        p=a[a[...,3]>128][:,:3]/255
        mx=p.max(1);mn=p.min(1)
        L.append(((mx+mn)/2).mean());S.append((mx-mn).mean())
    return np.mean(L),np.mean(S)
pick=lambda dd:[f'{dd}/{x}0.png' for x in ('E','S','SE')]
rl,rs=stats(pick(f'sprites/kg/{ref}'))
def tone(a,b,s):
    rgb=a[...,:3]
    g=rgb.mean(2,keepdims=True)
    rgb=g+(rgb-g)*s
    return np.concatenate([np.clip(rgb*b,0,255),a[...,3:]],2)
srcs=pick(raw)
b,s=1.0,1.0
for _ in range(12):
    tmp=[]
    for i,f in enumerate(srcs):
        a=np.array(Image.open(f).convert('RGBA')).astype(float)
        t=f'/tmp/_tone{i}.png';Image.fromarray(tone(a,b,s).astype(np.uint8)).save(t);tmp.append(t)
    l,sa=stats(tmp)
    b*=rl/l;s*=rs/sa
print(key,'亮度倍数',round(b,3),'饱和倍数',round(s,3))
for f in glob.glob(raw+'/*.png'):
    a=np.array(Image.open(f).convert('RGBA')).astype(float)
    Image.fromarray(tone(a,b,s).astype(np.uint8)).save(os.path.join(d,os.path.basename(f)))
