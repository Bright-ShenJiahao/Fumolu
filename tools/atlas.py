# 把 sprites/kg/<key>/*.png 打成一张图集 sprites/atlas/<key>.png + 坐标 sprites/atlas/<key>.js（减少网络请求）
import sys,os,json;from PIL import Image
for key in sys.argv[1:]:
    d=f'sprites/kg/{key}';names=sorted(n[:-4] for n in os.listdir(d) if n.endswith('.png') and n!='face.png')
    ims={n:Image.open(f'{d}/{n}.png').convert('RGBA') for n in names}
    W=1024;x=y=rowh=0;pos={}
    for n in sorted(names,key=lambda n:-ims[n].height):
        im=ims[n]
        if x+im.width>W:x=0;y+=rowh+1;rowh=0
        pos[n]=[x,y,im.width,im.height];x+=im.width+1;rowh=max(rowh,im.height)
    A=Image.new('RGBA',(W,y+rowh),(0,0,0,0))
    for n,(px,py,w,h) in pos.items():A.paste(ims[n],(px,py))
    A.save(f'sprites/atlas/{key}.png',optimize=True)
    open(f'sprites/atlas/{key}.js','w').write('Object.assign(window.ATLAS=window.ATLAS||{},'+json.dumps({key:pos})+');\n')
    print(key,A.size,os.path.getsize(f'sprites/atlas/{key}.png'))
