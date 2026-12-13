# 把 sprites/kg/<key>/*.png 打成图集 sprites/atlas/<key>.png，坐标统一写进 sprites/atlas/all.js（游戏每个角色只下载 1 张图）
# 用法：python3 tools/atlas.py          （全部角色）   python3 tools/atlas.py yb_nong gh_egui2   （指定）
import sys,os,json;from PIL import Image
keys=sys.argv[1:] or sorted(k for k in os.listdir('sprites/kg') if os.path.isdir(f'sprites/kg/{k}'))
os.makedirs('sprites/atlas',exist_ok=True)
LOSSY={'yb_nong2','yb_gong2','yb_dun2','gh_kuang2','gh_zibao2','gh_ggui2','zl22','zl32'}   # 新小怪：先缩到力士同等像素，再用 92 质量有损 WebP（体积约为无损的六成）
allf='sprites/atlas/all.js';ALL={}
if os.path.exists(allf):ALL=json.loads(open(allf).read().split(',',1)[1].rsplit(')',1)[0])
for key in keys:
    d=f'sprites/kg/{key}';names=sorted(n[:-4] for n in os.listdir(d) if n.endswith('.png') and n!='face.png')
    if not names:continue
    ims={n:Image.open(f'{d}/{n}.png').convert('RGBA') for n in names}
    W=2048 if max(i.width for i in ims.values())>90 else 1024;x=y=rowh=0;pos={}
    for n in sorted(names,key=lambda n:-ims[n].height):
        im=ims[n]
        if x+im.width>W:x=0;y+=rowh+1;rowh=0
        pos[n]=[x,y,im.width,im.height];x+=im.width+1;rowh=max(rowh,im.height)
    A=Image.new('RGBA',(W,y+rowh),(0,0,0,0))
    for n,(px,py,w,h) in pos.items():A.paste(ims[n],(px,py))
    (A.save(f'sprites/atlas/{key}.webp','WEBP',quality=92,method=6,alpha_quality=100) if key in LOSSY else A.save(f'sprites/atlas/{key}.webp','WEBP',lossless=True,method=6))
    ALL[key]=pos   # 无损 WebP，比 PNG 小 2/3
    print(key,A.size,os.path.getsize(f'sprites/atlas/{key}.webp')//1024,'KB')
for old in ['herohd.js','zl2.js','zl3.js']:
    if os.path.exists(f'sprites/atlas/{old}'):os.remove(f'sprites/atlas/{old}')
open(allf,'w').write('Object.assign(window.ATLAS=window.ATLAS||{},'+json.dumps(ALL,separators=(',',':'))+');\n')
