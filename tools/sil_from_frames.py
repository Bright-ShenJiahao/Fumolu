"""用游戏里现有的 16 帧×5 方向小图，生成灰色剪影表（16 列×5 行，每格 256），给新出图当姿势参考。
用法: python3 tools/sil_from_frames.py <kg目录> <输出png> <人物在格里的高度像素>"""
import sys
from PIL import Image,ImageDraw,ImageFont
src,out,TH=sys.argv[1],sys.argv[2],int(sys.argv[3])
D=['E','SE','S','NE','N'];DN=['朝右(正侧面)','朝右下','正面','朝右上(背)','背面']
A=['待机1','待机2','走1','走2','走3','走4','走5','走6','攻击1','攻击2','攻击3','受击','死1','死2','死3','死4']
fr={(r,c):Image.open(f'{src}/{d}{c}.png').convert('RGBA') for r,d in enumerate(D) for c in range(16)}
H0=max(f.getbbox()[3]-f.getbbox()[1] for (r,c),f in fr.items() if c<8)
k=TH/H0
G=Image.new('RGB',(4096,1280),(255,0,255));dr=ImageDraw.Draw(G)
ft=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',13)
for (r,c),f in fr.items():
    f=f.resize((round(f.width*k),round(f.height*k)),Image.NEAREST)
    a=f.split()[3].point(lambda v:255 if v>100 else 0)
    bb=a.getbbox();x0=c*256;y0=r*256
    gray=Image.new('RGB',f.size,(96,96,104))
    G.paste(gray,(x0+128-f.width//2,y0+256-21-bb[3]),a)
    dr.rectangle([x0,y0,x0+255,y0+255],outline=(0,0,0))
    dr.line([x0+4,y0+256-21,x0+251,y0+256-21],fill=(80,140,255))
    dr.text((x0+4,y0+3),f'{DN[r]}·{A[c]}',fill=(0,0,0),font=ft)
G.save(out)
