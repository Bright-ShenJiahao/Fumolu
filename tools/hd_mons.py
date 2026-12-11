# 高清像素试验：怪物按 2 倍高度重切成 <key>2（不进 HALF，1 倍绘制），元数据写 sprites/hd_full.js
import sys,json,re;sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from slice import slice16,magenta_fg
J={('art/ref/农兵_成图.webp','yb_nong',35),('art/ref/力士_成图.webp','yb_li',45),('art/ref/弓手_成图.webp','yb_gong',37),('art/ref/刀盾手_成图.webp','yb_dun',40),
   ('art/src/monsters/饿鬼2.webp','gh_egui',27),('art/src/monsters/骨弓鬼_提亮.webp','gh_ggui',37),('art/src/monsters/狂徒.webp','gh_kuang',42),('art/src/monsters/胀尸.webp','gh_zhang',50)}
def split_of(src):
    a=np.array(Image.open(src).convert('RGB')).astype(int);k=magenta_fg(a);W=k.shape[1]
    if W<3000:return W
    col=k.any(0);best=(0,W)
    s=None
    for x in range(2600,min(W,3900)):
        if not col[x]:
            if s is None:s=x
        else:
            if s is not None and x-s>best[0]:best=(x-s,(s+x)//2)
            s=None
    return best[1] if best[0]>30 else W
out={}
for src,key,h in sorted(J):
    try:
        k,m=slice16(src,key+'2',h*2,split_x=split_of(src));out['kg/'+key+'2']=m;print('ok',key)
    except AssertionError as e:
        H=Image.open(src).size[1];cuts=[round(H*i/5) for i in range(6)]
        try:k,m=slice16(src,key+'2',h*2,split_x=split_of(src),cuts=cuts);out['kg/'+key+'2']=m;print('ok(等分)',key)
        except AssertionError as e2:print('FAIL',key,e2)
open('sprites/hd_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(out)+');')
