# 中国树木素材：去品红背景、去溢色、按树种重新给树叶上色，切成 8 张
import numpy as np
from PIL import Image
src=np.asarray(Image.open('art/src/中国树木.png').convert('RGB')).astype(np.float32)
H,W,_=src.shape;R,G,B=src[...,0],src[...,1],src[...,2]
L=(R*.3+G*.59+B*.11)
mag=np.minimum(R,B)-G                          # 品红程度
bgL=L[5:30,5:30].mean()
isbg=(mag>150)&(np.abs(R-B)<40)
shadow=isbg&(L<bgL-8)
sh2=(~isbg)&(mag>40)&(L<95)          # 树根附近被品红染色的阴影边
isbg=isbg|sh2;shadow=shadow|sh2
alpha=np.where(isbg,0,255).astype(np.float32)
alpha[shadow]=np.clip((bgL-L[shadow])/bgL*255*1.6,0,150)
# 去溢色
spill=np.clip(np.minimum(R,B)-G,0,None)
leaf=(~isbg)&((B>G+6)|((R-B)>70)&(L>95))
yy,xx=np.mgrid[0:H,0:W]
def noise(s):
    rng=np.random.default_rng(s);n=rng.random((H//6+2,W//6+2));return np.kron(n,np.ones((6,6)))[:H,:W]
N=noise(1)
PAL={  # 每个树种两套色阶（暗→亮），按噪声混合出斑驳
 0:([28,34,22],[70,82,44],[150,150,80]),
 1:([24,36,26],[58,80,48],[120,140,84]),
 2:([60,40,14],[150,110,36],[236,196,96]),
 3:([40,48,34],[96,110,72],[176,180,120]),
 5:([40,46,18],[110,120,40],[200,196,96]),
 6:([58,30,14],[140,76,30],[214,150,70]),
 7:([26,34,20],[62,76,40],[130,138,80]),
}
ALT={0:([50,34,12],[140,100,34],[222,180,90]),1:([40,40,20],[100,100,40],[180,170,90]),2:([46,44,16],[110,110,40],[190,180,90]),
     3:([52,48,22],[130,120,60],[200,190,120]),5:([56,40,14],[150,110,40],[220,180,90]),6:([46,40,14],[120,110,36],[200,180,80]),7:([56,44,18],[140,110,46],[200,170,90])}
cw,ch=W/4,H/2
out=np.dstack([R-spill*.85,G,B-spill*.85]).clip(0,255)
lum=np.clip((L-35)/170,0,1)
def ramp(p,t):
    p=np.array(p,np.float32);a=np.where(t[...,None]<.5,p[0]+(p[1]-p[0])*(t[...,None]*2),p[1]+(p[2]-p[1])*((t[...,None]-.5)*2));return a
for k in range(8):
    if k not in PAL:continue
    x0,x1,y0,y1=int(k%4*cw),int((k%4+1)*cw),int(k//4*ch),int((k//4+1)*ch)
    m=np.zeros((H,W),bool);m[y0:y1,x0:x1]=True;m&=leaf
    if k==7:
        g=m&(xx>=x0+cw*0.62);out[g]=ramp(([70,52,24],[160,128,64],[226,198,120]),lum[g]);m&=xx<x0+cw*0.62
    t=lum[m];mix=(N[m]>[.75,.55,.7,.6,0,.6,.6,.6][k])[...,None]
    out[m]=np.where(mix,ramp(ALT[k],t),ramp(PAL[k],t))
out[shadow]=[14,10,8]
img=np.dstack([out,alpha]).astype(np.uint8)
Image.fromarray(img,'RGBA').save('/tmp/trees_full.png')
import os;os.makedirs('sprites/vil/trees',exist_ok=True)
for k in range(8):
    x0,x1,y0,y1=int(k%4*cw),int((k%4+1)*cw),int(k//4*ch),int((k//4+1)*ch)
    a=img[y0:y1,x0:x1];ys,xs=np.where(a[...,3]>20);ys2,xs2=np.where(a[...,3]>0)
    c=a[ys.min()-2:ys2.max()+2,xs2.min():xs2.max()+1]
    im0=Image.fromarray(c,'RGBA')
    for s,suf in [(.5,''),(1,'h')]:   # t{k}.png 普通；t{k}h.png 高清模式（原尺寸，画的时候缩一半）
        im=im0.resize((max(1,int(im0.width*s)),max(1,int(im0.height*s))),Image.LANCZOS);im.save(f'sprites/vil/trees/t{k}{suf}.png')
    print(k,im.size)
