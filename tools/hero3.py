# 主角 v3（铠甲方案 1）：A 图（待机走路）原尺寸不缩，存成 hero3；其余帧暂用 hnew 放大占位。由 hero_big.py 改来。
# 原注释：新出图 A 不缩小，原尺寸存成 hbig（0-7），游戏里用浏览器高质量缩放直接画。8-21/跑步/招式暂用 hnew 帧放大占位。
import sys,os,glob,shutil,json,re,numpy as np
sys.path.insert(0,'tools');from slice import magenta_fg
from PIL import Image
from scipy import ndimage
DIRS=['E','SE','S','NE','N']
a=np.array(Image.open('art/src/主角v3/A_待机走路.webp').convert('RGB')).astype(int);k=ndimage.binary_erosion(magenta_fg(a),np.ones((2,2)))
H,W=k.shape;ch,cw=H/5,W/7
def meta(key):
    f=[x for x in glob.glob('sprites/*_full.js') if f'"kg/{key}"' in open(x).read()][0]
    return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f).read(),re.S).group(1))[f'kg/{key}']
def cut(r,c):
    y0,y1,x0,x1=int(r*ch),int((r+1)*ch),int(c*cw),int((c+1)*cw);m=k[y0:y1,x0:x1]
    lab,n=ndimage.label(ndimage.binary_dilation(m,iterations=2));sz=ndimage.sum(m,lab,range(1,n+1));m=m&(lab==(np.argmax(sz)+1))
    ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    o=np.zeros((Y1-Y0,X1-X0,4),np.uint8);o[...,:3]=a[y0+Y0:y0+Y1,x0+X0:x0+X1];o[...,3]=m[Y0:Y1,X0:X1]*255
    # 去品红染色：边缘像素 R、B 都比 G 高很多的，往暗处拉
    r_,g_,b_=[o[...,i].astype(int) for i in range(3)];sp=(o[...,3]>0)&(r_-g_>60)&(b_-g_>60);o[sp,3]=0
    return o
gb=Image.open('sprites/kg/guard_dao2/S0.png').getbbox();GH=gb[3]-gb[1]
s0=cut(2,0);R=s0.shape[0]/GH;print('大图/守卫高度比',round(R,3))   # 大图帧在游戏里要缩 1/R 才和守卫一样高
Mn=meta('hnew');out='sprites/kg/hero3';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);F={}
hb=Image.open('sprites/kg/hnew/S0.png').getbbox();U=s0.shape[0]/(hb[3]-hb[1])   # hnew 帧放大到大图比例
for p in glob.glob('sprites/kg/hnew/*.png'):
    im=Image.open(p);n=os.path.basename(p)[:-4];im.resize((round(im.width*U),round(im.height*U)),Image.NEAREST).save(f'{out}/{n}.png');F[n]=[round(v*U,4) for v in Mn['f'][n]]
for r,dn in enumerate(DIRS):
    for c in range(7):
        o=cut(r,c);h,w=o.shape[:2];top=o[:max(1,int(h*.2)),:,3]>0;ax=float(np.median(np.where(top)[1]));pad=4
        can=np.zeros((h+pad*2,w+pad*2,4),np.uint8);can[pad:pad+h,pad:pad+w]=o;dy=Mn['f'][f'{dn}0'][3]*3*U
        for fr in ([0,1] if c==0 else [c+1]):
            Image.fromarray(can).save(f'{out}/{dn}{fr}.png');F[f'{dn}{fr}']=[round((w+pad*2)/3,4),round((h+pad*2)/3,4),round((ax+pad)/3,4),round((dy+pad)/3,4)]
M=dict(Mn);M['f']=F;open('sprites/hero3_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({'kg/hero3':M})+');')
for s_,d in [('hnewrun','hero3run'),('hnewmv','hero3mv')]:
    shutil.rmtree(f'sprites/kg/{d}',ignore_errors=True);shutil.copytree(f'sprites/kg/{s_}',f'sprites/kg/{d}')
    open(f'sprites/{d}_full.js','w').write(open(f'sprites/{s_}_full.js').read().replace(f'"kg/{s_}"',f'"kg/{d}"'))
print('KSC hero3 =',round(.5/U,4))
