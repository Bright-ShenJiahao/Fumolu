# 主角整体重切（hero_reslice）：每张旧 1x 帧在原图里找对应格子，一次缩到最终大小（旧×1.64 = 游戏里 82% 身高的预缩帧），不腐蚀、按块取偏暗色；背面 NE/N 0-7 去刀鞘。输出 /tmp/rs/<key>c，之后统一压色。
# 用法：python3 tools/hero_reslice.py herohd 主角高清.webp 主角补帧_背面.webp
# 按旧帧 1:1 生成 2 倍高清帧：给每张旧帧在原图里找最像的那一格，重新按 2 倍缩，放在同样位置；锚点 = 旧锚点 ×2
# 用法：python3 tools/hd2x_match.py herohd 主角高清.webp 主角补帧_背面.webp
import sys,os,json,shutil,re,numpy as np
sys.path.insert(0,'tools');from slice import magenta_fg,px_shrink,runs,_cols,_merge,PAD
from PIL import Image;from scipy import ndimage
key=sys.argv[1];srcs=sys.argv[2:]
cands=[];DI={'E':0,'SE':1,'S':2,'NE':3,'N':4}
def hcols(band,minw):   # 与 slice_herohd.py 相同：窄碎块、扁平的剑并到左边那帧
    C=_cols(band,25);out=[]
    for a,b in C:
        ys=np.where(band[:,a:b+1].any(1))[0];flat=ys.max()-ys.min()<band.shape[0]*.3
        if (b-a<minw or flat) and out:out[-1]=(out[-1][0],b)
        else:out.append((a,b))
    return out
for f in srcs:
    a=np.array(Image.open('art/src/'+f).convert('RGB'));k0=magenta_fg(a.astype(int));k=k0
    A=np.dstack([a,(k*255).astype(np.uint8)])
    rows=[(c,d-1) for c,d in zip([0,174,339,508,677],[174,339,508,677,850])] if f=='主角高清.webp' else _merge(runs(k0.any(1),20),6)
    for ri,(y0,y1) in enumerate(rows):
        band=k0[y0:y1+1];ci=-1
        for x0,x1 in (hcols(band,60) if f=='主角高清.webp' else hcols(band,40)+_cols(band,40)):
            yy,xx=np.where(band[:,x0:x1+1])
            if len(yy)<200:continue
            ci+=1;cell=Image.fromarray(A[y0+yy.min():y0+yy.max()+1,x0+xx.min():x0+xx.max()+1],'RGBA');cands.append((cell,f==srcs[0] and len(rows)==5,ri,ci,f))
K=1.64
def blk(c,w,h,BACK=False):   # 每个目标像素 = 对应原图块里前景像素的中位色；前景占 30% 以上就算实心
    a=np.array(c).astype(np.float32);H,W=a.shape[:2];o=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        for x in range(w):
            b=a[int(y*H/h):max(int(y*H/h)+1,int((y+1)*H/h)),int(x*W/w):max(int(x*W/w)+1,int((x+1)*W/w))].reshape(-1,4);f=b[(b[:,3]>0)&~(((b[:,0]-b[:,1])>40)&((b[:,2]-b[:,1])>40))]
            if len(f)>=len(b)*.35:L=f[:,:3].mean(1);o[y,x,:3]=f[np.argsort(L)[len(f)//3],:3];o[y,x,3]=255
    if not BACK:return Image.fromarray(o)
    # 去刀鞘：下半身、披风灰色区左侧的偏红像素
    r,g,bb=[o[...,i].astype(int) for i in range(3)];al=o[...,3]>0
    gray=al&(abs(r-g)<14)&(abs(g-bb)<14)&(r<90)
    for y in range(int(h*.67),h):   # 只在手以下（刀鞘下段），手臂不动
        xs=np.where(gray[y])[0]
        if len(xs)==0:continue
        L=xs.min()
        for x in range(0,L):
            if al[y,x] and r[y,x]>g[y,x]*1.5 and r[y,x]<140:o[y,x,3]=0
    from scipy import ndimage as nd
    lab,n=nd.label(o[...,3]>0)
    if n>1:
        sz=nd.sum(np.ones_like(lab),lab,range(1,n+1));keep=np.argmax(sz)+1
        for i in range(1,n+1):
            if i!=keep and sz[i-1]<40:o[lab==i,3]=0
    return Image.fromarray(o)
MED={f:np.median([c[0].height for c in cands if c[4]==f]) for f in srcs};cands=[c[:4] for c in cands if c[0].height<MED[c[4]]*1.45]   # 每张原图各自算中位高度   # 去掉右侧立绘
print('候选格',len(cands))
import glob
F=None
for fj in glob.glob('sprites/*_full.js'):
    t=open(fj).read()
    if '"kg/'+key+'"' in t:
        F=json.loads(t.split(',',1)[1].rsplit(')',1)[0])['kg/'+key];break
out=f'/tmp/rs/{key}';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);M={}
for nm,mt in F['f'].items():
    if not os.path.exists(f'sprites/kg/{key}/{nm}.png'):continue
    _m=re.match(r'(NE|N)(\d+)$',nm);BK=bool(key=='herohd' and _m and int(_m.group(2))<=7)
    old=np.array(Image.open(f'sprites/kg/{key}/{nm}.png').convert('RGBA')).astype(np.float32)
    al=old[...,3]>120;ys,xs=np.where(al);oy0,oy1,ox0,ox1=ys.min(),ys.max(),xs.min(),xs.max();w,h=ox1-ox0+1,oy1-oy0+1
    ref=old[oy0:oy1+1,ox0:ox1+1];best=None
    import re;mm_=re.match(r'([A-Z]+)(\d+)',nm);dr,fi=(DI.get(mm_.group(1),-1),int(mm_.group(2))) if mm_ else (-1,-1)
    def score(c):
        t=np.array(c.resize((w,h),Image.LANCZOS)).astype(np.float32)
        return np.abs((t[...,3]>120)!=(ref[...,3]>120)).mean()*3+np.abs(t[...,:3]-ref[...,:3]).mean()/255
    near=[] if BK else [c for c,main,ri,ci in cands if main and ri==dr and abs(ci-fi)<=1 and abs(c.width*h/c.height-w)<=4]
    if near:
        b2=min(((score(c),c) for c in near),key=lambda z:z[0])
        if b2[0]<.5:best=b2
    for c,main,ri,ci in (cands if best is None else []):
        if key=='herohd' and main==BK:continue   # 背面待机/走路只从补帧图找，其余只从主图找
        if abs(c.width*h/c.height-w)>(8 if BK else 3.5):continue
        t=np.array(c.resize((w,h),Image.LANCZOS)).astype(np.float32)
        d=np.abs((t[...,3]>120)!=(ref[...,3]>120)).mean()*3+np.abs(t[...,:3]-ref[...,:3]).mean()/255
        if best is None or d<best[0]:best=(d,c)
    if best is None:print('没找到',nm);continue
    c=best[1];can=Image.new('RGBA',(round(old.shape[1]*K),round(old.shape[0]*K)));can.paste(blk(c,round(w*K),round(h*K),BK),(round(ox0*K),round(oy0*K)))
    can.save(f'{out}/{nm}.png');M[nm]=[round(v*K,4) for v in mt]
    if best[0]>.35:print('差异偏大',nm,round(best[0],3))
import pickle;pickle.dump(M,open(out+'/meta.pkl','wb'))
if 0:open(f'sprites/{key}2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}2':F2})+');')
print('完成',len(M))
