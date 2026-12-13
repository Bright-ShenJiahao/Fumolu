# 用 herofix 处理原版高清主角所有帧 → hfx / hfxrun / hfxmv（帧号、锚点与 herohd2 等完全一致）
import sys,os,glob,shutil,json,re;sys.path.insert(0,'tools')
from herofix import fix
from PIL import Image
for src,dst in [('herohd2','hfx'),('herorun2','hfxrun'),('heromv2','hfxmv')]:
    d=f'sprites/kg/{dst}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    for p in glob.glob(f'sprites/kg/{src}/*.png'):fix(Image.open(p)).save(f'{d}/{os.path.basename(p)}')
    js=[f for f in glob.glob('sprites/*_full.js') if f'"kg/{src}"' in open(f).read()][0]
    t=open(js).read();m=re.search(r'Object\.assign\(window\.FULL=window\.FULL\|\|\{\},(.*)\);?\s*$',t,re.S);D=json.loads(m.group(1))
    open(f'sprites/{dst}_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{dst}':D[f'kg/{src}']})+');')
