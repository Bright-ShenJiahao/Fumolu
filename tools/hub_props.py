# 大本营物件：祭坛入口/铁匠铺/牌坊/药铺/大篝火/粮仓/告示板/武器架 → sprites/vil/*.png（与村庄物件同一套比例，药铺宽≈房子）
import sys,os,json,numpy as np
from PIL import Image;from scipy import ndimage
sys.path.insert(0,'tools');from slice import magenta_fg
NAMES=['altar','smithy','gate','pharmacy','bonfire','granary','board','rack']
a=np.array(Image.open('art/src/大本营物件.webp').convert('RGB'));k=magenta_fg(a.astype(int));H=a.shape[0]
lab,n=ndimage.label(ndimage.binary_dilation(k,iterations=22))
objs=[(s,int((lab[s]==i+1).sum()),i+1) for i,s in enumerate(ndimage.find_objects(lab))];objs=[o for o in objs if o[1]>5000]
objs.sort(key=lambda o:(min(2,(o[0][0].start+o[0][0].stop)//2//(H//3)),o[0][1].start))
assert len(objs)==8,len(objs)
_,ind=ndimage.distance_transform_edt(~k,return_indices=True);fill=a[ind[0],ind[1]]
sc=124/(objs[3][0][1].stop-objs[3][0][1].start);meta=json.load(open('sprites/vil/meta.json'))
for nm,(s,c,li) in zip(NAMES,objs):
    m=(lab[s]==li)&k[s];ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgb=fill[s][y0:y1,x0:x1];al=m[y0:y1,x0:x1];w,h=max(1,round((x1-x0)*sc)),max(1,round((y1-y0)*sc))
    R=np.array(Image.fromarray(rgb).resize((w,h),Image.LANCZOS));A=np.array(Image.fromarray((al*255).astype(np.uint8)).resize((w,h),Image.LANCZOS))>110
    q=np.array(Image.fromarray(R).quantize(colors=32,method=Image.MEDIANCUT,dither=Image.NONE).convert('RGB'))
    qi=q.astype(int);A&=~(((qi[...,0]-qi[...,1])>38)&((qi[...,2]-qi[...,1])>26))
    Image.fromarray(np.dstack([q,(A*255).astype(np.uint8)]),'RGBA').save(f'sprites/vil/{nm}.png');meta[nm]=[w,h]
json.dump(meta,open('sprites/vil/meta.json','w'));print({n:meta[n] for n in NAMES})
