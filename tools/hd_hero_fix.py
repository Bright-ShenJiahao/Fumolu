# herohd2：背面/斜后方 0-7 换成补帧图；所有方向 0-7（待机+走路）锚点放在斗笠中心，脚贴地 → 走路不晃
import sys,json,re,numpy as np;sys.path.insert(0,'tools')
from PIL import Image
from slice import magenta_fg,runs,px_shrink,PAD
from scipy import ndimage
F='sprites/herohd2_full.js';D=json.loads(re.search(r',(\{.*\})\);',open(F).read()).group(1));M=D['kg/herohd2']['f']
def hat(m):   # m: alpha mask → 斗笠中心 x、帽宽
    ys,xs=np.where(m);y0=ys.min();h=ys.max()-y0+1;top=m[y0:y0+max(2,int(h*.2))];ux=np.where(top)[1]
    return float(np.median(ux)),max(np.ptp(np.where(r)[0]) for r in top if r.any())
ref=np.array(Image.open('sprites/kg/herohd2/S0.png'))[:,:,3]>120;_,HW=hat(ref)
a=np.array(Image.open('art/src/主角补帧_背面.webp').convert('RGB'));k=magenta_fg(a.astype(int));k=ndimage.binary_erosion(k,np.ones((3,3)))
for r,d in enumerate(['NE','N']):
    y0,y1=runs(k.any(1),20)[r];band=k[y0:y1+1];col=ndimage.binary_dilation(band.any(0),iterations=6);C=[c for c in runs(col,20) if band[:,c[0]:c[1]+1].sum()>2000]
    assert len(C)==8,(d,len(C))
    x0,x1=C[0];_,hw=hat(band[:,x0:x1+1]);sc=HW/hw
    for f,(x0,x1) in enumerate(C):
        sub=band[:,x0:x1+1];ys,xs=np.where(sub);b=(x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
        cell=Image.fromarray(np.dstack([a[b[1]:b[3]+1,b[0]:b[2]+1],(k[b[1]:b[3]+1,b[0]:b[2]+1]*255).astype(np.uint8)]),'RGBA')
        w,h=max(1,round(cell.width*sc)),max(1,round(cell.height*sc));o=Image.new('RGBA',(w+PAD*2,h+PAD*2));o.paste(px_shrink(cell,w,h),(PAD,PAD));o.save(f'sprites/kg/herohd2/{d}{f}.png')
for d in ['E','SE','S','NE','N']:
    for f in range(8):
        im=np.array(Image.open(f'sprites/kg/herohd2/{d}{f}.png'));m=im[:,:,3]>120;hx,_=hat(m);ys=np.where(m.any(1))[0]
        M[f'{d}{f}']=[round(im.shape[1]/3,2),round(im.shape[0]/3,2),round(hx/3,4),round((im.shape[0]-1-ys.max())/3,4)]
open(F,'w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(D)+');');print('ok')
