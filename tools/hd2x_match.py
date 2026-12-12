# 按旧帧 1:1 生成 2 倍高清帧：给每张旧帧在原图里找最像的那一格，重新按 2 倍缩，放在同样位置；锚点 = 旧锚点 ×2
# 用法：python3 tools/hd2x_match.py herohd 主角高清.webp 主角补帧_背面.webp
import sys,os,json,shutil,numpy as np
sys.path.insert(0,'tools');from slice import magenta_fg,px_shrink,runs,_cols,_merge,PAD
from PIL import Image;from scipy import ndimage
key=sys.argv[1];srcs=sys.argv[2:]
cands=[]
def hcols(band,minw):   # 与 slice_herohd.py 相同：窄碎块、扁平的剑并到左边那帧
    C=_cols(band,25);out=[]
    for a,b in C:
        ys=np.where(band[:,a:b+1].any(1))[0];flat=ys.max()-ys.min()<band.shape[0]*.3
        if (b-a<minw or flat) and out:out[-1]=(out[-1][0],b)
        else:out.append((a,b))
    return out
for f in srcs:
    a=np.array(Image.open('art/src/'+f).convert('RGB'));k0=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k0,np.ones((3,3)))
    A=np.dstack([a,(k*255).astype(np.uint8)])
    rows=[(c,d-1) for c,d in zip([0,174,339,508,677],[174,339,508,677,850])] if f=='主角高清.webp' else _merge(runs(k0.any(1),20),6)
    for y0,y1 in rows:
        band=k0[y0:y1+1]
        for x0,x1 in (hcols(band,60) if f=='主角高清.webp' else hcols(band,40)+_cols(band,40)):
            yy,xx=np.where(band[:,x0:x1+1])
            if len(yy)<200:continue
            cell=Image.fromarray(A[y0+yy.min():y0+yy.max()+1,x0+xx.min():x0+xx.max()+1],'RGBA');cands.append(cell)
print('候选格',len(cands))
F=json.loads(open(f'sprites/{key}_full.js').read().split(',',1)[1].rsplit(')',1)[0])['kg/'+key]
out=f'sprites/kg/{key}2';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);M={}
for nm,mt in F['f'].items():
    old=np.array(Image.open(f'sprites/kg/{key}/{nm}.png').convert('RGBA')).astype(np.float32)
    al=old[...,3]>120;ys,xs=np.where(al);oy0,oy1,ox0,ox1=ys.min(),ys.max(),xs.min(),xs.max();w,h=ox1-ox0+1,oy1-oy0+1
    ref=old[oy0:oy1+1,ox0:ox1+1];best=None
    for c in cands:
        if abs(c.width*h/c.height-w)>3.5:continue
        t=np.array(c.resize((w,h),Image.LANCZOS)).astype(np.float32)
        d=np.abs((t[...,3]>120)!=(ref[...,3]>120)).mean()*3+np.abs(t[...,:3]-ref[...,:3]).mean()/255
        if best is None or d<best[0]:best=(d,c)
    if best is None:print('没找到',nm);continue
    c=best[1];can=Image.new('RGBA',(old.shape[1]*2,old.shape[0]*2));can.paste(px_shrink(c,w*2,h*2),(ox0*2,oy0*2))
    can.save(f'{out}/{nm}.png');M[nm]=[round(v*2,4) for v in mt]
    if best[0]>.35:print('差异偏大',nm,round(best[0],3))
F2=dict(F);F2['f']=M
open(f'sprites/{key}2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}2':F2})+');')
print('完成',len(M))
