# 怪物统一调色：明暗拉到 20..180，饱和度压到 0.35，暗部偏冷紫。重切某个怪之后对它再跑一次：python3 tools/tone.py yb_nong
import sys,glob,numpy as np;from PIL import Image
W=np.array([.299,.587,.114])
for k in sys.argv[1:]:
    fs=[f for f in sorted(glob.glob(f'sprites/kg/{k}/*.png')) if not f.endswith('face.png')]
    A=[np.array(Image.open(f).convert('RGBA')).astype(float) for f in fs]
    P=np.concatenate([a[a[...,3]>128][:,:3] for a in A]);L=P@W;lo,hi=np.percentile(L,2),np.percentile(L,98)
    sat=((P.max(1)-P.min(1))/np.maximum(P.max(1),1)).mean();ss=min(1,.35/sat)
    for f,a in zip(fs,A):
        c=a[...,:3];l=c@W;g=l[...,None];c=g+(c-g)*ss
        l2=np.clip((l-lo)/(hi-lo),0,1)*160+20;c=c*(l2/np.maximum(l,1))[...,None]
        t=np.clip((70-l2)/70,0,1)[...,None]*.35;c=c*(1-t)+np.array([40,28,52])*t
        a[...,:3]=np.clip(c,0,255);Image.fromarray(a.astype(np.uint8)).save(f)
