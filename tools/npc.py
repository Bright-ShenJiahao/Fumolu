# 村民 NPC：4 行（村长/铁匠/药师/小孩）× 10 帧（5 方向 × 2 帧待机）→ sprites/kg/npc_*，sprites/npc_full.js
import sys,json,numpy as np;sys.path.insert(0,'tools')
from PIL import Image
from scipy import ndimage
from slice import magenta_fg,runs,px_shrink,PAD
DIRS=['E','SE','S','NE','N'];KEYS=[('npc_elder',40),('npc_smith',42),('npc_herb',38),('npc_kid',28)]
a=np.array(Image.open('art/src/村民.webp').convert('RGB'));k=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k,np.ones((3,3)))
R=runs(k.any(1),20);assert len(R)==4,R;out={}
for (key,TH),(y0,y1) in zip(KEYS,R):
    band=k[y0:y1+1];col=ndimage.binary_dilation(band.any(0),iterations=6);C=[c for c in runs(col,20) if band[:,c[0]:c[1]+1].sum()>2000];assert len(C)==10,(key,len(C))
    import os,shutil;d=f'sprites/kg/{key}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    bb=[];
    for x0,x1 in C:
        ys,xs=np.where(band[:,x0:x1+1]);bb.append((x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max()))
    sc=TH/np.median([b[3]-b[1]+1 for b in bb]);meta={}
    for i,b in enumerate(bb):
        cell=Image.fromarray(np.dstack([a[b[1]:b[3]+1,b[0]:b[2]+1],(k[b[1]:b[3]+1,b[0]:b[2]+1]*255).astype(np.uint8)]),'RGBA')
        w,h=max(1,round(cell.width*sc)),max(1,round(cell.height*sc));o=Image.new('RGBA',(w+PAD*2,h+PAD*2));o.paste(px_shrink(cell,w,h),(PAD,PAD))
        nm=DIRS[i//2]+str(i%2);o.save(f'{d}/{nm}.png')
        m=np.array(o)[:,:,3]>120;ys,xs=np.where(m);top=ys.min();hx=float(np.median(xs[ys<top+max(2,int((ys.max()-top)*.2))]))
        meta[nm]=[round(o.width/3,2),round(o.height/3,2),round(hx/3,4),round((o.height-1-ys.max())/3,4)]
    out['kg/'+key]={'n':2,'dirs':DIRS,'f':meta};print(key,'ok')
open('sprites/npc_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(out)+');')
