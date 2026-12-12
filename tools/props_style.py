# 把出图道具统一成地面那种像素规则：去品红 → 缩到游戏大小 → 压 8 色 → 统一光向（上亮下暗）→ 1 像素深色描边
# 用法：python3 tools/props_style.py art/src/地宫道具.webp dg 6   （输出 sprites/props/dg0.png…）
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0,'tools');from slice import magenta_fg
src,prefix,H=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 90
NC=int(sys.argv[4]) if len(sys.argv)>4 else 12;OW=int(sys.argv[5]) if len(sys.argv)>5 else 1   # 色数、描边宽度（高清版：2 倍尺寸、32 色、2 像素描边）
a=np.array(Image.open(src).convert('RGB'));k=magenta_fg(a.astype(int))
R,G,B=[a[...,i].astype(int) for i in range(3)];shadow=(~k)&(np.minimum(R,B)-G>60)&((R+B)/2<200)   # 品红化的投影：扔掉，游戏里统一画
k=ndimage.binary_opening(k,np.ones((3,3)))
lab,n=ndimage.label(ndimage.binary_dilation(k,iterations=18));objs=[o for o in ndimage.find_objects(lab) if (o[0].stop-o[0].start)*(o[1].stop-o[1].start)>4000]
objs.sort(key=lambda o:(round(o[0].start/300),o[1].start))
os.makedirs('sprites/props',exist_ok=True);out=[]
for idx,o in enumerate(objs):
    m=k[o]&(lab[o]==lab[o][k[o]].max() if False else True);sub=a[o]
    ys,xs=np.where(m);sub=sub[ys.min():ys.max()+1,xs.min():xs.max()+1];m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
    im=Image.fromarray(np.dstack([sub,(m*255).astype(np.uint8)]),'RGBA')
    sc=H/max(im.height,im.width*.8)*(1.35 if im.height>im.width*1.8 else 1);w,h=max(1,round(im.width*sc)),max(1,round(im.height*sc))
    im=im.resize((w,h),Image.LANCZOS);A=np.array(im).astype(float);mg=np.minimum(A[...,0],A[...,2])-A[...,1];al=(A[...,3]>110)&~((mg>25)&(A[...,0]>90))   # 去掉残留品红
    c=A[...,:3];l=c@[.299,.587,.114];g=l[...,None];hot=(c[...,0]>170)&(c[...,0]>c[...,2]+60);c=g+(c-g)*.85               # 轻微降饱和
    yy=np.linspace(1.12,.82,h)[:,None,None];c2=c*yy*.9;c=np.where(hot[...,None],c,c2)                          # 统一光向：上亮下暗，整体压暗贴近地宫
    q=Image.fromarray(np.clip(c,0,255).astype(np.uint8),'RGB').quantize(colors=NC,method=Image.MEDIANCUT,dither=Image.NONE).convert('RGB')
    rgb=np.array(q);b_=OW;P=np.zeros((h+2*b_,w+2*b_,4),np.uint8);P[b_:-b_,b_:-b_,:3]=rgb;P[b_:-b_,b_:-b_,3]=al*255
    big=np.zeros((h+2*b_,w+2*b_),bool);big[b_:-b_,b_:-b_]=al;ol=ndimage.binary_dilation(big,np.ones((3,3)),iterations=OW)&~big
    P[ol]=[22,16,14,255]                                                          # 1 像素深色描边
    Image.fromarray(P,'RGBA').save(f'sprites/props/{prefix}{idx}.png');out.append((w+2,h+2))
print(len(objs),out)
