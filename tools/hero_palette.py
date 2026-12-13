# 重切后统一：基础/跑步帧腰带提成鲜红（和招式帧一致），然后全部主角帧共用一套调色板（QC 色）
import glob,os,shutil,numpy as np,pickle,json
from PIL import Image
QC=28
def belt(a):
    r,g,b=a[...,0],a[...,1],a[...,2];al=a[...,3]>0;ys=np.where(al.any(1))[0];y0,H=ys.min(),ys.max()-ys.min()
    band=np.zeros(al.shape,bool);band[int(y0+H*.50):int(y0+H*.62)]=True
    m=band&al&(r>g*2.3)&(r>b*1.8)
    a[m,0]=np.clip(r[m]*1.75+10,0,255);a[m,1]=np.clip(g[m]*.9,0,255);a[m,2]=np.clip(b[m]*1.0,0,255)
F={}
for k in ['herohd','herorun','heromv']:
    for p in glob.glob(f'/tmp/rs/{k}/*.png'):
        a=np.array(Image.open(p).convert('RGBA')).astype(np.float32)
        if k!='heromv':belt(a)
        F[(k,os.path.basename(p))]=a
# 全局调色板：所有帧的实心像素拼一起做 median cut
px=np.concatenate([a[a[...,3]>0][:,:3] for a in F.values()]).astype(np.uint8)
pal=Image.fromarray(px[None,:,:]).quantize(colors=QC,method=Image.MEDIANCUT,dither=Image.NONE)
for (k,n),a in F.items():
    al=a[...,3]>0;rgb=Image.fromarray(a[...,:3].astype(np.uint8)).quantize(palette=pal,dither=Image.NONE).convert('RGB')
    o=np.dstack([np.array(rgb),(al*255).astype(np.uint8)]);d=f'sprites/kg/{k}2c';os.makedirs(d,exist_ok=True)
    Image.fromarray(o).save(f'{d}/{n}')
for k in ['herohd','herorun','heromv']:
    M=pickle.load(open(f'/tmp/rs/{k}/meta.pkl','rb'))
    src=[f for f in glob.glob('sprites/*_full.js') if f'"kg/{k}2c"' in open(f).read()][0]
    import re;D=json.loads(re.search(r',(\{.*\})\);?\s*$',open(src).read(),re.S).group(1))[f'kg/{k}2c']
    D['f']={n:[round(v/3,4) if False else v for v in m] for n,m in M.items()}
    open(src,'w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{k}2c':D})+');')
    print(k,len(M))
