# 新出的小怪动作帧（两张 8 列×5 行：待机走路 0-7、攻击受击死亡 8-15）→ sprites/kg/<key>/ 原尺寸 + full.js
# 不缩放图片；左右基准=黄头巾中心（倒地帧用身体中心），上下基准=每行靴底中位线。
# 用法：python3 tools/mon_build.py yb_nong2 art/src/怪物v2/农兵_1待机走路.webp art/src/怪物v2/农兵_2攻击死亡.webp
import sys,os,json,shutil,numpy as np;sys.path.insert(0,'tools')
from slice import magenta_fg
from PIL import Image
from scipy import ndimage
key,s1,s2=sys.argv[1:4];DIRS=['E','SE','S','NE','N']
def cells(p):
    a=np.array(Image.open(p).convert('RGB')).astype(int);k=magenta_fg(a);H,W=k.shape;out={}
    for r in range(5):
        for c in range(8):
            y0,y1,x0,x1=int(r*H/5),int((r+1)*H/5),int(c*W/8),int((c+1)*W/8);m=k[y0:y1,x0:x1].copy()
            lab,n=ndimage.label(ndimage.binary_dilation(m,iterations=3));sz=ndimage.sum(m,lab,range(1,n+1))
            m&=np.isin(lab,[i+1 for i in range(n) if sz[i]>=max(200,sz.max()*.02)]);out[(r,c)]=(a[y0:y1,x0:x1],m)
    return out
def boot(rgb,m):
    dark=m&(rgb.max(-1)<110);rows=np.where(dark.sum(1)>=4)[0];return rows.max() if len(rows) else np.where(m.any(1))[0].max()
def headx(rgb,m):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2];y=m&(r>170)&(g>120)&(b<110)&(r>b+70)
    return float(np.median(np.where(y)[1])) if y.sum()>40 else None
A=cells(s1);B=cells(s2);out=f'sprites/kg/{key}';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);F={}
for ri,dn in enumerate(DIRS):
    fr=[(A,c) for c in range(8)]+[(B,c) for c in range(8)]
    footA=np.median([boot(*A[(ri,c)]) for c in range(8)]);footB=np.median([boot(*B[(ri,c)]) for c in range(4)])   # 死亡帧不参与脚底线
    for f,(S,c) in enumerate(fr):
        rgb,m=S[(ri,c)];ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;pad=4
        o=np.zeros((Y1-Y0+2*pad,X1-X0+2*pad,4),np.uint8);o[pad:-pad,pad:-pad,:3]=rgb[Y0:Y1,X0:X1];o[pad:-pad,pad:-pad,3]=m[Y0:Y1,X0:X1]*255
        hx=headx(rgb,m)
        if f>=12 or hx is None:hx=float(np.median(xs))   # 倒地：身体中心
        foot=footA if S is A else footB
        Image.fromarray(o).save(f'{out}/{dn}{f}.png')
        F[f'{dn}{f}']=[round(o.shape[1]/3,4),round(o.shape[0]/3,4),round((hx-X0+pad)/3,4),round((Y1-1-foot+pad)/3,4)]
open(f'sprites/{key}_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}':{'n':16,'dirs':DIRS,'f':F}})+');')
s0=Image.open(f'{out}/S0.png');print(key,'S0 高',s0.height-8)
