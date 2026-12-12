# 高清模式用的场景物件 2 倍版：村庄物件/大本营物件 → sprites/vilhd/，地宫贴花 → sprites/dghd/（同名、尺寸 ×2）
import sys,os,json,subprocess,numpy as np
from PIL import Image
sys.path.insert(0,'tools')
os.makedirs('sprites/vilhd',exist_ok=True);os.makedirs('sprites/dghd',exist_ok=True)
import village_props;village_props.run('art/src/村庄物件.webp','sprites/vilhd',256)
src=open('tools/hub_props.py').read().replace("sc=124/","sc=248/").replace("sprites/vil/","sprites/vilhd/")
exec(compile(src,'hub_props_hd','exec'),{'__name__':'hub'})
import dungeon_tiles as DT
from slice import magenta_fg,_merge,runs,_cols
b=np.array(Image.open('art/src/地宫贴花.webp').convert('RGB'));kb=magenta_fg(b.astype(int));boxes=[]
for y0,y1 in _merge(runs(kb.any(1),5),12):
    for x0,x1 in _cols(kb[y0:y1+1],150):boxes.append((y0,y1+1,x0,x1+1))
imgs=[DT.crop_rgba(b,kb,bx) for bx in boxes];big=max(max(i.size) for i in imgs);sc=56/big
for i,im in enumerate(imgs):DT.decal(im,sc*2).save(f'sprites/dghd/d{i}.png')
# 核对：每张 hd 图尺寸应约为原图 2 倍
for d,hd in [('sprites/vil','sprites/vilhd'),('sprites/dg','sprites/dghd')]:
    for f in sorted(os.listdir(hd)):
        if not f.endswith('.png') or not os.path.exists(f'{d}/{f}'):continue
        a=Image.open(f'{d}/{f}').size;h=Image.open(f'{hd}/{f}').size
        if abs(h[0]-2*a[0])>3 or abs(h[1]-2*a[1])>3:print('尺寸不是2倍',d,f,a,h)
print('done')
