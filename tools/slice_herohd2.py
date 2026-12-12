# 高清模式用：同 slice_herohd.py，但切成 64 高（显示时 1:1，不放大）
import sys,os,json,shutil,numpy as np
sys.path.insert(0,'tools');from slice import magenta_fg,_cols as _c0,px_shrink,PAD,DIRS
def _cols(band,minw):
    C=_c0(band,25);out=[]
    for a,b in C:
        ys=np.where(band[:,a:b+1].any(1))[0];flat=ys.max()-ys.min()<band.shape[0]*.3
        if (b-a<minw or flat) and out:out[-1]=(out[-1][0],b)   # 窄碎块、扁平的剑并到左边那帧
        else:out.append((a,b))
    return out
from PIL import Image;from scipy import ndimage
a=np.array(Image.open('art/src/主角高清.webp').convert('RGB'));k0=magenta_fg(a.astype(int))
k=ndimage.binary_erosion(k0,np.ones((3,3)));A=np.dstack([a,(k*255).astype(np.uint8)])
cuts=[0,174,339,508,677,850];MAP=[0,1,2,3,5,6,7,8,9,10,11,12,13,14,16,17,18,19,20,21,22,23]
TH=64;d='sprites/kg/herohd2';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
C=_cols(k0[0:174],60);ys,_=np.where(k0[0:174,C[0][0]:C[0][1]+1]);SC=TH/(ys.max()-ys.min()+1)
meta={}
for r in range(5):
    y0,y1=cuts[r],cuts[r+1];band=k0[y0:y1];C=_cols(band,60);assert len(C)==24
    info=[]
    for c in range(24):
        cx0,cx1=C[c];m=band[:,cx0:cx1+1];yy,xx=np.where(m);a1,a2,b1,b2=yy.min(),yy.max(),xx.min(),xx.max()
        mm=m[a1:a2+1,b1:b2+1];hh=mm.shape[0];uy,ux=np.where(mm[int(hh*.06):max(int(hh*.42),int(hh*.06)+2),:])
        info.append((cx0+b1,cx0+b2,a1,a2,float(np.median(ux)) if len(ux) else mm.shape[1]/2))
    base=float(np.median([info[c][3] for c in range(2,9)]));amed=float(np.median([info[c][4] for c in range(2,9)]))*SC+PAD
    for gi,c in enumerate(MAP):
        x0,x1,a1,a2,axr=info[c];cell=Image.fromarray(A[y0+a1:y0+a2+1,x0:x1+1],'RGBA')
        w=max(1,round(cell.width*SC));h=max(1,round(cell.height*SC))
        o=Image.new('RGBA',(w+PAD*2,h+PAD*2),(0,0,0,0));o.paste(px_shrink(cell,w,h),(PAD,PAD))
        nm=DIRS[r]+str(gi);o.save(f'{d}/{nm}.png')
        dy=(a2-base)*SC+PAD;dyr=round(PAD) if gi<8 else round(min(PAD+2,max(PAD-2,dy)))
        ax=round(min(amed+1.5,max(amed-1.5,axr*SC+PAD)))
        meta[nm]=[round(w/3,2),round(h/3,2),round(ax/3,4),round(dyr/3,4)]
open('sprites/herohd2_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({'kg/herohd2':{'n':22,'dirs':DIRS,'f':meta}})+');')
