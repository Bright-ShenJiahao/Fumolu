# 霞鹜文楷（OFL 免费商用）子集：只保留游戏里用到的字 → fonts/wenkai.woff2
# 字体来源：npm 包 lxgw-wenkai-webfont（放在 /tmp/fnt/package）。新增文字后重跑：python3 tools/font_subset.py
import re,os
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.merge import Merger
SRC='/tmp/fnt/package'
s=open('index.html').read()
chars=set(c for c in s if ord(c)>127)|set(chr(c) for c in range(32,127))|set('，。！？：；、…「」（）—·')
css=open(SRC+'/lxgwwenkai-regular.css').read()
blocks=re.findall(r"url\(['\"]?\./files/([^'\")]+\.woff2)['\"]?\)[^}]*?unicode-range:\s*([^;}]+)",css)
def rng(rs):
    out=[]
    for r in rs.split(','):
        m=re.match(r'U\+([0-9A-Fa-f?]+)(?:-([0-9A-Fa-f]+))?',r.strip());a=m.group(1)
        if '?' in a:out.append((int(a.replace('?','0'),16),int(a.replace('?','F'),16)))
        else:out.append((int(a,16),int(m.group(2),16) if m.group(2) else int(a,16)))
    return out
B=[(f,rng(r)) for f,r in blocks];need={}
for c in chars:
    for f,R in B:
        if any(lo<=ord(c)<=hi for lo,hi in R):need.setdefault(f,set()).add(c);break
parts=[]
for f,cs in need.items():
    ft=TTFont(f'{SRC}/files/{f}');o=subset.Options();o.layout_features=['*'];sb=subset.Subsetter(o);sb.populate(text=''.join(cs));sb.subset(ft)
    ft.flavor=None;p=f'/tmp/fnt/p_{len(parts)}.ttf';ft.save(p);parts.append(p)
m=Merger().merge(parts);m.flavor='woff2';os.makedirs('fonts',exist_ok=True);m.save('fonts/wenkai.woff2')
print(len(chars),'字',os.path.getsize('fonts/wenkai.woff2')//1024,'KB')
