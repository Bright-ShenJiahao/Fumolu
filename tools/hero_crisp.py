# 主角高清帧「预缩」：游戏里 herohd2 被实时缩到 0.656 倍（平滑插值）→ 描边和暗部被背景冲淡、发白发灰。
# 这里离线按块取中位色缩到 0.656（不做半透明混合），存成 *c key，游戏里按 1:1 像素画，再加 1px 描边。
import os,glob,shutil,json,re,numpy as np
from PIL import Image
S=0.82   # 缩到守卫同样的绘制倍率（游戏里再 ×0.8，和守卫/小兵一样平滑缩放 + 2px 描边）
def blk(im,w,h):
    a=np.array(im.convert('RGBA')).astype(np.float32);H,W=a.shape[:2];o=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        for x in range(w):
            y0,y1=int(y*H/h),max(int(y*H/h)+1,int((y+1)*H/h));x0,x1=int(x*W/w),max(int(x*W/w)+1,int((x+1)*W/w))
            b=a[y0:y1,x0:x1].reshape(-1,4);f=b[b[:,3]>0]
            if len(f)>=len(b)*.4:
                L=f[:,:3].mean(1);o[y,x,:3]=f[np.argsort(L)[len(f)//3],:3];o[y,x,3]=255   # 偏暗的那个色，保住暗部和描边
    return Image.fromarray(o)
for src in ['herohd2','herorun2','heromv2']:
    dst=src+'c';d=f'sprites/kg/{dst}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    js=[f for f in glob.glob('sprites/*_full.js') if f'"kg/{src}"' in open(f).read()][0]
    t=open(js).read();D=json.loads(re.search(r',(\{.*\})\);?\s*$',t,re.S).group(1))[f'kg/{src}']
    for p in glob.glob(f'sprites/kg/{src}/*.png'):
        im=Image.open(p);w,h=max(1,round(im.width*S)),max(1,round(im.height*S))
        blk(im,w,h).save(f'{d}/{os.path.basename(p)}')
    D2=dict(D);D2['f']={k:[round(v*S,4) for v in m] for k,m in D['f'].items()}
    open(f'sprites/{dst}_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{dst}':D2})+');')
    print(dst,len(os.listdir(d)))
