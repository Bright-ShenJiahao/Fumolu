# 高清模式用：同 moves.py 的几何，输出 ×2 像素 → sprites/kg/heromv2
# 切主角新招式（挑/刺/踹/跳劈）→ sprites/kg/heromv，帧号 0-2 挑 3-5 刺 6-8 踹 9-12 跳劈
import sys;sys.path.insert(0,'tools')
from slice import magenta_fg,px_shrink,runs,PAD
from PIL import Image
import numpy as np,json,os,shutil
from scipy import ndimage
S='art/src/moves/'
def load(f):
    im=Image.open(S+f).convert('RGB');a=np.array(im);k=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k,np.ones((3,3)))
    return a,k
def cells(a,k,row):
    R=runs(k.any(1),20)[row];y0,y1=R;band=k[y0:y1+1]
    col=ndimage.binary_dilation(band.any(0),iterations=6);C=[c for c in runs(col,20) if band[:,c[0]:c[1]+1].sum()>3000]
    out=[]
    for x0,x1 in C:
        sub=band[:,x0:x1+1];ys,xs=np.where(sub)
        out.append((x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max()))
    return out
def hatw(k,b):
    x0,y0,x1,y1=b;m=k[y0:y1+1,x0:x1+1];h=m.shape[0];top=m[:int(h*.22)]
    ws=[np.where(r)[0] for r in top if r.any()];w=max(r.max()-r.min() for r in ws)
    ux=np.where(top)[1];return w,x0+float(np.median(ux))
REFW={};REFH={}
for d in ['E','SE','S','NE','N']:
    im=np.array(Image.open(f'sprites/kg/herohd/{d}0.png'))[:,:,3]>120;ys,xs=np.where(im);h=ys.max()-ys.min()+1
    top=im[ys.min():ys.min()+int(h*.22)];REFH[d]=h;REFW[d]=max(np.ptp(np.where(r)[0]) for r in top if r.any())
DIRS=['E','SE','S','NE','N']
SH={f:load(f) for f in ['挑.webp','刺.webp','踹.webp','跳劈.webp','补帧1.webp','补帧2.webp']}
CC={}
def C(f,r):
    if (f,r) not in CC:CC[(f,r)]=cells(*SH[f],r)
    return CC[(f,r)]
# 每个方向每个招式：[(文件,行,帧)] ；第一帧决定缩放和地面
P={}
for i,d in enumerate(DIRS):
    P[(d,'tiao')]=[('挑.webp',i,j) for j in range(3)]
for i,d in enumerate(['E','SE','S']):
    P[(d,'ci')]=[('刺.webp',i,j) for j in range(3)]
    P[(d,'jump')]=[('跳劈.webp',i if d!='S' else 1,j) for j in range(4)]
P[('NE','ci')]=[('补帧2.webp',3,0),('补帧2.webp',4,1),('补帧2.webp',4,2)]
P[('N','ci')]=[('补帧2.webp',4,j) for j in range(3)]
P[('E','chuai')]=[('踹.webp',0,j) for j in range(3)];P[('SE','chuai')]=[('踹.webp',1,j) for j in range(3)]
P[('S','chuai')]=[('补帧2.webp',5,j) for j in range(3)];P[('NE','chuai')]=[('踹.webp',3,j) for j in range(3)]
P[('N','chuai')]=[('补帧1.webp',6,j) for j in range(3)]
P[('S','jump')]=[('补帧2.webp',0,0),('补帧2.webp',0,1),('跳劈.webp',1,2),('跳劈.webp',1,3)]
P[('NE','jump')]=[('补帧2.webp',1,0),('补帧2.webp',1,1),('补帧2.webp',2,2),('补帧2.webp',1,3)]
P[('N','jump')]=[('补帧2.webp',2,j) for j in range(4)]
BASE={'tiao':0,'ci':3,'chuai':6,'jump':9}
out='sprites/kg/heromv2';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);F={}
for (d,mv),L in P.items():
    f0,r0,j0=L[0];a,k=SH[f0];b0=C(f0,r0)[j0];hw,hx=hatw(k,b0);g=b0[3]
    fs,rs,js=L[-1] if mv!="jump" else L[0];bs=C(fs,rs)[js];sc=(REFH[d]/(bs[3]-bs[1]+1)*(1.0 if mv!="jump" else 1.12)+REFW[d]/hw)/2
    for n,(f,r,j) in enumerate(L):
        a,k=SH[f];x0,y0,x1,y1=C(f,r)[j]
        if f!=f0 or r!=r0:   # 借来的帧：用它自己那一行第一帧做参照
            bb=C(f,r)[0];_,hx2=hatw(k,bb);hx_,g_=hx2,bb[3]
        else:hx_,g_=hx,g
        cell=Image.fromarray(np.dstack([a[y0:y1+1,x0:x1+1],(k[y0:y1+1,x0:x1+1]*255).astype(np.uint8)]),'RGBA')
        w=max(1,round(cell.width*sc));h=max(1,round(cell.height*sc));im=px_shrink(cell,w*2,h*2)
        can=Image.new('RGBA',((w+PAD*2)*2,(h+PAD*2)*2));can.paste(im,(PAD*2,PAD*2))
        nm=f'{d}{BASE[mv]+n}';can.save(f'{out}/{nm}.png')
        _,hxf=hatw(k,(x0,y0,x1,y1));ax=(hxf-x0)*sc+PAD;dy=(y1-g_)*sc+PAD
        if mv=='jump' and n==2:dy=PAD   # 劈下这帧：脚落回地面
        F[nm]=[round(can.width/3,2),round(can.height/3,2),round(ax*2/3,4),round(dy*2/3,4)]
open('sprites/heromv2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({'kg/heromv2':{'n':13,'dirs':DIRS,'f':F}})+');')
print(len(F),{k:C(*k).__len__() for k in CC})
