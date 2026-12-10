# 村庄物件：品红底素材表 -> 按同一比例缩到原生像素（游戏里 2 倍绘制）
import sys,os,json,numpy as np
from PIL import Image;from scipy import ndimage
sys.path.insert(0,os.path.dirname(__file__));from slice import magenta_fg
NAMES=['house_ok','house_burnt','house_frame','barrels','well','fence','hay','cart','wall','tree','fire','sign']
def run(src,out,house_w=128):
    a=np.array(Image.open(src).convert('RGB'));k=magenta_fg(a.astype(int))
    lab,n=ndimage.label(ndimage.binary_dilation(k,iterations=14))
    objs=[(s,int((lab[s]==i+1).sum()),i+1) for i,s in enumerate(ndimage.find_objects(lab))]
    objs=[o for o in objs if o[1]>800]
    objs.sort(key=lambda o:((o[0][0].start+o[0][0].stop)//2//230,o[0][1].start))
    assert len(objs)==12,len(objs)
    # 背景像素用最近的物件颜色填，缩小时边缘不带品红
    _,ind=ndimage.distance_transform_edt(~k,return_indices=True);fill=a[ind[0],ind[1]]
    sc=house_w/(objs[0][0][1].stop-objs[0][0][1].start);meta={}
    for nm,(s,c,li) in zip(NAMES,objs):
        m=(lab[s]==li)&k[s];ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        rgb=fill[s][y0:y1,x0:x1];al=m[y0:y1,x0:x1]
        w,h=max(1,round((x1-x0)*sc)),max(1,round((y1-y0)*sc))
        R=np.array(Image.fromarray(rgb).resize((w,h),Image.LANCZOS));A=np.array(Image.fromarray((al*255).astype(np.uint8)).resize((w,h),Image.LANCZOS))>110
        q=np.array(Image.fromarray(R).quantize(colors=32,method=Image.MEDIANCUT,dither=Image.NONE).convert('RGB'))
        qi=q.astype(int);A&=~(((qi[...,0]-qi[...,1])>38)&((qi[...,2]-qi[...,1])>26))   # 去掉残留的品红边
        Image.fromarray(np.dstack([q,(A*255).astype(np.uint8)]),'RGBA').save(f'{out}/{nm}.png');meta[nm]=[w,h]
    json.dump(meta,open(f'{out}/meta.json','w'));print(meta)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
