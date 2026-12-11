# 狼人士兵：主图 5 行（E SE S NE N）× 16 帧，SE 行用单独补图（art/src/狼人士兵_右下.webp，1 行 16 帧）→ sprites/kg/langren
import sys,json,os,shutil,numpy as np;sys.path.insert(0,'tools')
from PIL import Image
from scipy import ndimage
from slice import magenta_fg,runs,px_shrink,PAD
DIRS=['E','SE','S','NE','N'];key='langren';TH=48
def rows(src,nrow):
    a=np.array(Image.open(src).convert('RGB'));k=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k,np.ones((2,2)))
    lab,_=ndimage.label(k);sz=ndimage.sum(k,lab,range(1,lab.max()+1));k=np.isin(lab,1+np.where(sz>200)[0])
    R=runs(k.any(1),20);assert len(R)==nrow,(src,R);out=[]
    for y0,y1 in R:
        band=k[y0:y1+1];col=ndimage.binary_dilation(band.any(0),iterations=2);C=[c for c in runs(col,15) if band[:,c[0]:c[1]+1].sum()>800];assert len(C)==16,(src,len(C))
        fr=[]
        for x0,x1 in C:
            ys,xs=np.where(band[:,x0:x1+1]);X0,Y0,X1,Y1=x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max()
            fr.append(Image.fromarray(np.dstack([a[Y0:Y1+1,X0:X1+1],(k[Y0:Y1+1,X0:X1+1]*255).astype(np.uint8)]),'RGBA'))
        out.append(fr)
    return out
M=rows('art/src/狼人士兵.webp',5);M[1]=rows('art/src/狼人士兵_右下.webp',1)[0]
d=f'sprites/kg/{key}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);meta={}
for r in range(5):
    sc=TH/M[r][0].height
    for f,cell in enumerate(M[r]):
        w,h=max(1,round(cell.width*sc)),max(1,round(cell.height*sc));o=Image.new('RGBA',(w+PAD*2,h+PAD*2));o.paste(px_shrink(cell,w,h),(PAD,PAD))
        nm=DIRS[r]+str(f);o.save(f'{d}/{nm}.png')
        m=np.array(o)[:,:,3]>120;ys,xs=np.where(m);bot=ys.max();top=ys.min()
        # 锚点：活着的帧用头部（顶部 18%）的横向中位数，走路迈腿、刀盾摆动都不会带着整个人左右晃；倒地帧用脚
        hx=float(np.median(xs[ys<top+max(3,int((bot-top)*.18))])) if f<12 else float(np.median(xs[ys>bot-max(3,int((bot-top)*.15))]))
        meta[nm]=[round(o.width/3,2),round(o.height/3,2),round(hx/3,4),round((o.height-1-bot)/3,4)]
open('sprites/langren_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({'kg/'+key:{'n':16,'dirs':DIRS,'f':meta}})+');');print('ok')
