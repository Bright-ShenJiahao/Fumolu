# 地宫贴图：正方形俯视贴图 -> 等距菱形地块 / 墙块 / 贴花（原生半分辨率，游戏里 2 倍最近邻绘制）
import sys,os,json,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__));from slice import magenta_fg,runs,_merge,_cols
NW,NH,WHN=64,32,36   # 地块 64x32，墙高 36（=WH/2）
SS=4                 # 超采样倍数
def quant(rgba,colors=24):
    a=np.array(rgba);al=(a[...,3]>127)
    q=np.array(Image.fromarray(a[...,:3]).quantize(colors=colors,method=Image.MEDIANCUT,dither=Image.NONE).convert('RGB'))
    return Image.fromarray(np.dstack([q,(al*255).astype(np.uint8)]),'RGBA')
def sample(tex,u,v):
    T=np.asarray(tex,dtype=np.float32);h,w=T.shape[:2]
    x=np.clip((u%1.0)*w,0,w-1).astype(int);y=np.clip((v%1.0)*h,0,h-1).astype(int);return T[y,x]
def floor_tile(tex,shade=1.0):
    W,H=NW*SS,NH*SS;ys,xs=np.mgrid[0:H,0:W]+.5;X=xs/SS;Y=ys/SS
    u=(X-NW/2)/NW+Y/NH; v=-(X-NW/2)/NW+Y/NH
    rgb=sample(tex,u,v)*shade
    big=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize((NW,NH),Image.LANCZOS)
    yy,xx=np.mgrid[0:NH,0:NW]+.5;m=(np.abs(xx-NW/2)/(NW/2)+np.abs(yy-NH/2)/(NH/2))<=1.06
    return quant(Image.fromarray(np.dstack([np.array(big),(m*255).astype(np.uint8)]),'RGBA'))
def wall_tile(face,top):
    W,H=NW,NH+WHN;out=np.zeros((H*SS,W*SS,4),np.float32)
    ys,xs=np.mgrid[0:H*SS,0:W*SS]+.5;X=xs/SS;Y=ys/SS
    # 顶面菱形
    u=(X-NW/2)/NW+Y/NH; v=-(X-NW/2)/NW+Y/NH;mt=(u>=0)&(u<=1)&(v>=0)&(v<=1)
    out[mt,:3]=sample(top,u,v)[mt]*0.92;out[mt,3]=255
    # 左侧面（亮）/ 右侧面（暗）
    L=X<NW/2;edge=np.where(L,NH/2+X*0.5,NH-(X-NW/2)*0.5);fy=(Y-edge)/WHN;mf=(fy>=0)&(fy<=1)&~mt
    fu=np.where(L,X/(NW/2),(X-NW/2)/(NW/2))
    col=sample(face,fu*0.9,fy)*np.where(L,0.95,0.68)[...,None]
    out[mf,:3]=col[mf];out[mf,3]=255
    big=Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA').resize((W,H),Image.LANCZOS)
    return quant(big)
def decal(img,scale):
    w,h=img.size;img=img.resize((max(1,int(w*scale*SS)),max(1,int(h*scale*SS))),Image.LANCZOS)
    r=img.rotate(45,resample=Image.BICUBIC,expand=True);r=r.resize((max(1,r.width//SS),max(1,r.height//(2*SS))),Image.LANCZOS)
    return quant(r,16)
def crop_rgba(a,k,box):
    y0,y1,x0,x1=box;sub=a[y0:y1,x0:x1];m=k[y0:y1,x0:x1];ys,xs=np.where(m)
    sub=sub[ys.min():ys.max()+1,xs.min():xs.max()+1];m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
    return Image.fromarray(np.dstack([sub,(m*255).astype(np.uint8)]),'RGBA')
if __name__=='__main__':
    tiles_src,dec_src,out=sys.argv[1],sys.argv[2],sys.argv[3]
    a=np.array(Image.open(tiles_src).convert('RGB'));k=magenta_fg(a.astype(int))
    R=_merge(runs(k.any(1),5),12);cells=[]
    for y0,y1 in R:
        for x0,x1 in _merge(runs(k[y0:y1+1].any(0),5),25):
            m=k[y0:y1+1,x0:x1+1];ys,xs=np.where(m);cells.append(Image.fromarray(a[y0+ys.min():y0+ys.max()+1,x0+xs.min():x0+xs.max()+1]))
    assert len(cells)==16,len(cells)
    floors=cells[0:8]+[cells[15]]                       # 8 种石板 + 泥土
    for i,t in enumerate(floors):floor_tile(t).save(f'{out}/f{i}.png')
    top=cells[12].resize((cells[12].width,cells[12].width))
    for i,fc in enumerate(cells[8:12]):wall_tile(fc,top).save(f'{out}/w{i}.png')
    b=np.array(Image.open(dec_src).convert('RGB'));kb=magenta_fg(b.astype(int));n=0;sizes=[]
    boxes=[]
    for y0,y1 in _merge(runs(kb.any(1),5),12):
        for x0,x1 in _cols(kb[y0:y1+1],150):boxes.append((y0,y1+1,x0,x1+1))
    imgs=[crop_rgba(b,kb,bx) for bx in boxes];big=max(max(i.size) for i in imgs);sc=56/big
    for i,im in enumerate(imgs):decal(im,sc).save(f'{out}/d{i}.png')
    json.dump({'floor':len(floors),'wall':4,'decal':len(imgs)},open(f'{out}/count.json','w'));print(len(floors),4,len(imgs))
