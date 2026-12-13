# 新出的主角 A 图（待机+走路，7 列×5 行）→ 试验 key hnew（帧 0-7 替换，其余帧沿用 herohd2c；跑步/招式沿用）
import sys,os,glob,shutil,json,re,numpy as np
sys.path.insert(0,'tools');from slice import magenta_fg
from PIL import Image
from scipy import ndimage
DIRS=['E','SE','S','NE','N']
a=np.array(Image.open('art/src/新主角A/A_待机走路.webp').convert('RGB')).astype(int);k=magenta_fg(a)
H,W=k.shape;ch,cw=H/5,W/7
def meta(key):
    f=[x for x in glob.glob('sprites/*_full.js') if f'"kg/{key}"' in open(x).read()][0]
    return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f).read(),re.S).group(1))[f'kg/{key}']
M=meta('herohd2c')
def cut(r,c):
    y0,y1,x0,x1=int(r*ch),int((r+1)*ch),int(c*cw),int((c+1)*cw);m=k[y0:y1,x0:x1]
    lab,n=ndimage.label(ndimage.binary_dilation(m,iterations=2));sz=ndimage.sum(m,lab,range(1,n+1));big=lab==(np.argmax(sz)+1)
    m=m&big;ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgb=a[y0+Y0:y0+Y1,x0+X0:x0+X1];al=m[Y0:Y1,X0:X1];return rgb,al
def shrink(rgb,al,s):   # 块内取中位色（只取前景），前景占 45% 以上算实心
    h,w=al.shape;H2,W2=max(1,round(h*s)),max(1,round(w*s));o=np.zeros((H2,W2,4),np.uint8)
    for y in range(H2):
        for x in range(W2):
            y0,y1=int(y*h/H2),max(int(y*h/H2)+1,int((y+1)*h/H2));x0,x1=int(x*w/W2),max(int(x*w/W2)+1,int((x+1)*w/W2))
            m=al[y0:y1,x0:x1];
            if m.mean()>=.45:o[y,x,:3]=np.median(rgb[y0:y1,x0:x1][m],0);o[y,x,3]=255
    return o
# 统一缩放：正面待机高度 → 现有 S0 高度
r0,a0=cut(2,0);old=Image.open('sprites/kg/herohd2c/S0.png');ob=old.getbbox();S=(ob[3]-ob[1])/a0.shape[0];print('缩放',round(S,3))
out='sprites/kg/hnew';shutil.rmtree(out,ignore_errors=True);shutil.copytree('sprites/kg/herohd2c',out);F=dict(M['f'])
frames=[]
for r,dn in enumerate(DIRS):
    for c in range(7):
        rgb,al=cut(r,c);o=shrink(rgb,al,S);frames.append((dn,c,o))
# 全部帧共用调色板 28 色
px=np.concatenate([o[o[...,3]>0][:,:3] for _,_,o in frames]);pal=Image.fromarray(px[None]).quantize(colors=28,method=Image.MEDIANCUT,dither=Image.NONE)
for dn,c,o in frames:
    q=np.array(Image.fromarray(o[...,:3]).quantize(palette=pal,dither=Image.NONE).convert('RGB'));o[...,:3]=q
    h,w=o.shape[:2];top=o[:max(1,int(h*.2)),:,3]>0;ax=float(np.median(np.where(top)[1]))   # 锚点 x：斗笠中心
    dy=M['f'][f'{dn}0'][3]*3;pad=2;can=np.zeros((h+pad*2,w+pad*2,4),np.uint8);can[pad:pad+h,pad:pad+w]=o
    im=Image.fromarray(can)
    for fr in ([0,1] if c==0 else [c+1]):
        im.save(f'{out}/{dn}{fr}.png');F[f'{dn}{fr}']=[round((w+pad*2)/3,4),round((h+pad*2)/3,4),round((ax+pad)/3,4),round((dy+pad)/3,4)]
M2=dict(M);M2['f']=F
open('sprites/hnew_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({'kg/hnew':M2})+');')
for s,d in [('herorun2c','hnewrun'),('heromv2c','hnewmv')]:
    shutil.rmtree(f'sprites/kg/{d}',ignore_errors=True);shutil.copytree(f'sprites/kg/{s}',f'sprites/kg/{d}')
    t=open(f'sprites/{s}_full.js').read().replace(f'"kg/{s}"',f'"kg/{d}"');open(f'sprites/{d}_full.js','w').write(t)
print('ok')
