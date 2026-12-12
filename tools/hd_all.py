# 怪物 2 倍高清帧（按旧帧 1:1）：
# 1) 用当年的 slice16 参数先按 1 倍重切，和旧帧逐张比对；一致的帧 → 用 2 倍重切的那张
# 2) 对不上的帧（当年后来换过/调过色）→ 旧帧最近邻放大 2 倍，保证位置和颜色不变
# 锚点、尺寸一律 = 旧 meta ×2。输出 sprites/kg/<key>2 + sprites/<key>2_full.js
import sys,os,json,glob,shutil,importlib
import numpy as np
from PIL import Image
sys.path.insert(0,'tools');import slice as SL
def old_meta(key):
    for fj in glob.glob('sprites/*_full.js'):
        t=open(fj).read()
        if '"kg/'+key+'"' in t:return json.loads(t.split(',',1)[1].rsplit(')',1)[0])['kg/'+key]
def split_of(src):
    a=np.array(Image.open(src).convert('RGB')).astype(int);k=SL.magenta_fg(a);W=k.shape[1]
    if W<3000:return W
    col=k.any(0);best=(0,W);s=None
    for x in range(2600,min(W,3900)):
        if not col[x]:
            if s is None:s=x
        else:
            if s is not None and x-s>best[0]:best=(x-s,(s+x)//2)
            s=None
    return best[1] if best[0]>30 else W
def try_slice(src,key,h,K,out,**kw):
    SL.K=K
    try:return SL.slice16(src,key,h,outdir=out,**kw)
    except AssertionError:
        H=Image.open(src).size[1];cuts=[round(H*i/5) for i in range(6)]
        try:return SL.slice16(src,key,h,outdir=out,cuts=cuts,**kw)
        except AssertionError as e:print('切图失败',key,e);return None
def same(a,b):
    if a.size!=b.size:return False
    x=np.array(a.convert('RGBA'))[...,3]>128;y=np.array(b.convert('RGBA'))[...,3]>128   # 只比轮廓：颜色当年 tone.py 调过
    return (x!=y).mean()<.01
def build(key,src,h,tone=True,**kw):
    M=old_meta(key);d=f'sprites/kg/{key}2';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    ok=0;r1=r2=None
    if src:
        r1=try_slice(src,key,h,1,'/tmp/hd1',**kw);r2=try_slice(src,key,h,2,'/tmp/hd2',**kw) if r1 else None
    fb=[]
    for nm in M['f']:
        old=Image.open(f'sprites/kg/{key}/{nm}.png')
        p1,p2=f'/tmp/hd1/{key}/{nm}.png',f'/tmp/hd2/{key}/{nm}.png'
        if r2 and os.path.exists(p1) and os.path.exists(p2) and same(Image.open(p1),old):
            Image.open(p2).save(f'{d}/{nm}.png');ok+=1
        else:fb.append((nm,old))
    if tone and ok:os.system(f'python3 tools/tone.py {key}2')   # 只对新切的原色帧调色，和旧帧同样处理
    for nm,old in fb:old.resize((old.width*2,old.height*2),Image.NEAREST).save(f'{d}/{nm}.png')
    for extra in ['face.png']:
        if os.path.exists(f'sprites/kg/{key}/{extra}'):shutil.copy(f'sprites/kg/{key}/{extra}',f'{d}/{extra}')
    M2=dict(M);M2['f']={n:[round(v*2,4) for v in m] for n,m in M['f'].items()}
    open(f'sprites/{key}2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}2':M2})+');')
    print(f'{key}: 高清 {ok}/{len(M["f"])}',flush=True)
def oh(key):   # 旧帧 S0 的内容高度 = 当年的 target_h
    a=np.array(Image.open(f'sprites/kg/{key}/S0.png'))[:,:,3]>120;ys=np.where(a.any(1))[0];return ys.max()-ys.min()+1
def main():
    J={'yb_nong':('art/ref/农兵_成图.webp',35),'yb_li':('art/ref/力士_成图.webp',45),'yb_gong':('art/ref/弓手_成图.webp',37),'yb_dun':('art/ref/刀盾手_成图.webp',40),
       'gh_egui':('art/src/monsters/饿鬼2.webp',27),'gh_ggui':('art/src/monsters/骨弓鬼_提亮.webp',37),'gh_kuang':('art/src/monsters/狂徒.webp',42),'gh_zhang':('art/src/monsters/胀尸.webp',50),
       'gh_jiang':('art/src/monsters/黄巾尸.webp',None),'zl':('art/src/monsters/张梁_人形.webp',None),'zl2':('art/src/monsters/张梁_尸蛇.webp',None),'zl3':('art/src/monsters/张梁_尸蛇.webp',None)}
    for key in sys.argv[1:] or J:
        src,h=J[key]
        sx=3350 if key.startswith('gh_') else split_of(src)
        build(key,src,h or oh(key),split_x=sx)

# ---- 切不出 16 列的表（鬼类、张梁）：逐帧按轮廓匹配 ----
from scipy import ndimage
def cells_of(src):
    a=np.array(Image.open(src).convert('RGB'));k0=SL.magenta_fg(a.astype(int));k=ndimage.binary_erosion(k0,np.ones((3,3)))
    A=np.dstack([a,(k*255).astype(np.uint8)]);rows=SL._merge(SL.runs(k0.any(1),20),6);out=[]
    for ri,(y0,y1) in enumerate(rows):
        band=k0[y0:y1+1];seen=set()
        for C in (SL._cols(band,split=False),SL._cols(band),SL._cols(band,20,split=False)):
            for x0,x1 in C:
                if (x0,x1) in seen:continue
                seen.add((x0,x1));yy,xx=np.where(band[:,x0:x1+1])
                if len(yy)<150:continue
                out.append((Image.fromarray(A[y0+yy.min():y0+yy.max()+1,x0+xx.min():x0+xx.max()+1],'RGBA'),ri,len(rows)))
    return out
def build_match(key,srcs,tone=True):
    M=old_meta(key);d=f'sprites/kg/{key}2';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    C=[c for s in srcs for c in cells_of(s)];DI={'E':0,'SE':1,'S':2,'NE':3,'N':4};fb=[];ok=0
    import re
    for nm in M['f']:
        old=Image.open(f'sprites/kg/{key}/{nm}.png');o=np.array(old.convert('RGBA'));al=o[...,3]>128
        ys,xs=np.where(al);oy0,ox0=ys.min(),xs.min();w,h=xs.max()-ox0+1,ys.max()-oy0+1;ref=al[oy0:oy0+h,ox0:ox0+w]
        m_=re.match(r'([A-Z]+)\d',nm);dr=DI.get(m_.group(1),-1) if m_ else -1
        def bestof(L):
            b=(1,None)
            for c,ri,nr in L:
                if abs(c.width*h/c.height-w)>3:continue
                t=np.array(c.resize((w,h),Image.LANCZOS))[...,3]>120;e=(t!=ref).mean()
                if e<b[0]:b=(e,c)
            return b
        best=bestof([x for x in C if x[2]>=5 and x[1]==dr])
        if best[0]>=.06:
            b2=bestof(C)
            if b2[0]<best[0]:best=b2
        if best[0]<.09:
            can=Image.new('RGBA',(old.width*2,old.height*2));can.paste(SL.px_shrink(best[1],w*2,h*2),(ox0*2,oy0*2));can.save(f'{d}/{nm}.png');ok+=1
        else:fb.append((nm,old))
    if tone and ok:os.system(f'python3 tools/tone.py {key}2')
    for nm,old in fb:old.resize((old.width*2,old.height*2),Image.NEAREST).save(f'{d}/{nm}.png')
    if os.path.exists(f'sprites/kg/{key}/face.png'):shutil.copy(f'sprites/kg/{key}/face.png',f'{d}/face.png')
    M2=dict(M);M2['f']={n:[round(v*2,4) for v in m] for n,m in M['f'].items()}
    open(f'sprites/{key}2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}2':M2})+');')
    print(f'{key}: 高清 {ok}/{len(M["f"])}（轮廓匹配）',flush=True)

if __name__=='__main__':
    G={'gh_egui':['art/src/monsters/饿鬼2.webp'],'gh_ggui':['art/src/monsters/骨弓鬼_提亮.webp'],'gh_kuang':['art/src/monsters/狂徒.webp'],'gh_zhang':['art/src/monsters/胀尸.webp'],
       'gh_jiang':['art/src/monsters/黄巾尸.webp','art/src/monsters/黄巾尸_大图.webp','art/src/monsters/黄巾尸_补帧.webp'],'gh_zibao':['art/src/monsters/瘦爆尸.webp','art/src/monsters/瘦爆尸_补帧.webp'],
       'zl':['art/src/monsters/张梁_人形.webp'],'zl2':['art/src/monsters/张梁_人形.webp'],'zl3':['art/src/monsters/张梁_尸蛇.webp']}
    ks=sys.argv[1:]
    if ks and ks[0]=='match':
        for k in ks[1:]:build_match(k,G[k])
    else:
        sys.argv=[sys.argv[0]]+ks;main()
