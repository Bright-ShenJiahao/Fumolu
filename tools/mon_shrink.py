"""把新怪帧缩到和力士一样的像素密度（只缩一次，LANCZOS），同步改 full.js 坐标。
用法: python3 tools/mon_shrink.py <key> <倍数>   读 sprites/kg/<key>_raw 经调色后的 sprites/kg/<key>/，备份到 <key>_big"""
import sys,os,shutil,glob,json,re
from PIL import Image
key,f=sys.argv[1],float(sys.argv[2])
d=f'sprites/kg/{key}';big=d+'_big'
if not os.path.isdir(big):
    shutil.copytree(d,big)
for p in glob.glob(big+'/*.png'):
    im=Image.open(p);w,h=im.size
    im.resize((max(1,round(w*f)),max(1,round(h*f))),Image.LANCZOS).save(os.path.join(d,os.path.basename(p)))
js=f'sprites/{key}_full.js';bk=js+'.big'
if not os.path.exists(bk):
    shutil.copy(js,bk)
s=open(bk).read();o=json.loads(s[s.index('{"'):s.rindex(')')])
for k,v in o[f'kg/{key}']['f'].items():
    o[f'kg/{key}']['f'][k]=[round(x*f,4) for x in v]
open(js,'w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(o)+');')
