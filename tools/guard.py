# 村口守卫：每张 5 行（方向 E SE S NE N）× 5 帧（待机 待机 举 刺 待机）→ sprites/kg/<key>，sprites/guard_full.js
import sys,json,os,shutil,numpy as np;sys.path.insert(0,'tools')
from PIL import Image
from scipy import ndimage
from slice import magenta_fg,runs,px_shrink,PAD
DIRS=['E','SE','S','NE','N'];out={}
for src,key,TH in [('art/src/守卫_长戟.webp','guard_ji',58),('art/src/守卫_刀盾.webp','guard_dao',46)]:
    a=np.array(Image.open(src).convert('RGB'));k=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k,np.ones((3,3)))
    lab,_=ndimage.label(k);sz=ndimage.sum(k,lab,range(1,lab.max()+1));k=np.isin(lab,1+np.where(sz>400)[0])
    R=runs(k.any(1),20);assert len(R)==5,(key,R)
    d=f'sprites/kg/{key}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);meta={};bbs=[]
    for r,(y0,y1) in enumerate(R):
        band=k[y0:y1+1];col=ndimage.binary_dilation(band.any(0),iterations=8);C=[c for c in runs(col,20) if band[:,c[0]:c[1]+1].sum()>1500];assert len(C)==5,(key,r,len(C),C)
        for f,(x0,x1) in enumerate(C):
            ys,xs=np.where(band[:,x0:x1+1]);bbs.append((r,f,x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max()))
    sc=TH/np.median([b[5]-b[3]+1 for b in bbs if b[1]==0])
    for r,f,x0,y0,x1,y1 in bbs:
        cell=Image.fromarray(np.dstack([a[y0:y1+1,x0:x1+1],(k[y0:y1+1,x0:x1+1]*255).astype(np.uint8)]),'RGBA')
        w,h=max(1,round(cell.width*sc)),max(1,round(cell.height*sc));o=Image.new('RGBA',(w+PAD*2,h+PAD*2));o.paste(px_shrink(cell,w,h),(PAD,PAD))
        nm=DIRS[r]+str(f);o.save(f'{d}/{nm}.png')
        m=np.array(o)[:,:,3]>120;ys,xs=np.where(m)
        # 锚点：脚的中间（底部 15% 的像素横向中位数），避免长戟把重心拉偏
        bot=ys.max();hx=float(np.median(xs[ys>bot-max(3,int((bot-ys.min())*.15))]))
        meta[nm]=[round(o.width/3,2),round(o.height/3,2),round(hx/3,4),round((o.height-1-bot)/3,4)]
    out['kg/'+key]={'n':5,'dirs':DIRS,'f':meta};print(key,'ok',len(meta))
open('sprites/guard_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(out)+');')
