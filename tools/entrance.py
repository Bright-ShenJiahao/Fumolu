# 地宫入口：去品红、去溢色、压暗降饱和，输出 sprites/vil/entrance.png，打印门洞锚点
import numpy as np
from PIL import Image
a=np.asarray(Image.open('art/src/地宫入口.png').convert('RGB')).astype(np.float32)
R,G,B=a[...,0],a[...,1],a[...,2];L=R*.3+G*.59+B*.11;mag=np.minimum(R,B)-G
bg=(mag>120)&(np.abs(R-B)<60)
edge=(~bg)&(mag>30)                      # 品红晕边
al=np.where(bg,0,255).astype(np.float32);al[edge]=np.clip(255-(mag[edge]-30)*2.2,0,255)
sp=np.clip(mag,0,None)[...,None]*np.array([1,0,1])
c=np.clip(a-sp*.9,0,255)
g=c.mean(axis=2,keepdims=True);c=g+(c-g)*.78;c*=.82            # 降饱和、压暗，贴近荒野
img=np.dstack([c,al]).astype(np.uint8)
ys,xs=np.where(al>40);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
im=Image.fromarray(img[y0:y1,x0:x1],'RGBA');s=.5;im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
im.save('sprites/vil/entrance.png');print(im.size,'anchor',int((470-x0)*s),int((700-y0)*s))
