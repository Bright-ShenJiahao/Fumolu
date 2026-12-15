from PIL import Image, ImageDraw, ImageFont
W,H=30,32
g=[['.']*W for _ in range(H)]
def rect(x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if 0<=x<W and 0<=y<H: g[y][x]=c
# 边界：山石/竹林
for x in range(W): g[0][x]='R'; g[H-1][x]='B'
for y in range(H): g[y][0]='B'; g[y][W-1]='R'
rect(1,1,8,2,'R'); rect(9,1,11,1,'B')
# 溪流：瀑布在东北，沿东侧弯曲向南流出
rect(22,0,27,2,'F')
path=[(24,3),(23,6),(23,9),(24,12),(25,15),(24,18),(23,21),(23,24),(24,27),(25,30),(25,31)]
import math
for (x,y),(x2,y2) in zip(path,path[1:]):
    n=max(abs(x2-x),abs(y2-y))*4
    for k in range(n+1):
        cx=x+(x2-x)*k/n; cy=y+(y2-y)*k/n
        for dx in range(-1,3):
            xx=int(round(cx))+dx; yy=int(round(cy))
            if 0<=xx<W and 0<=yy<H: g[yy][xx]='W'
# 溪东：未开放区（竹林+山崖）
for y in range(1,H-1):
    for x in range(W-2,W-1):
        if g[y][x]=='.': g[y][x]='R'
for y in range(3,H-1):
    row=g[y]; xs=[x for x in range(W) if row[x]=='W']
    if xs:
        for x in range(max(xs)+1,W-1):
            if row[x]=='.': row[x]='B' if (x+y)%3 else 'R'
# 石桥（通往未开放区）
rect(23,12,27,13,'H'); rect(28,12,28,13,'L')
# 主路：南门 → 广场 → 北面传送阵
rect(13,14,16,30,'=')   # 南北主路 4 格
rect(13,4,16,9,'=')
rect(17,12,22,13,'=')   # 广场到石桥
rect(5,11,8,12,'=')     # 广场到铁匠
rect(5,18,8,19,'=')     # 到药铺
rect(5,24,12,25,'=')    # 到仓库
# 广场
rect(9,9,20,15,'Q')
g[12][14]='T'; g[12][15]='T'   # 古树(2格)
g[10][17]='Z'                  # 村长
g[14][19]='w'                  # 水井
# 传送阵 北
rect(13,4,16,6,'P')
# 南门
rect(13,31,16,31,'G')
g[27][14]='X'                  # 出生点
# 建筑
rect(2,8,5,11,'S'); g[12][3]='f'          # 铁匠铺 + 炉火棚
rect(2,15,5,18,'Y'); g[19][2]='y'; g[19][4]='y'   # 药铺 + 晒药竹匾
rect(2,22,5,25,'C')                        # 仓库(预留)
rect(8,3,10,5,'h'); rect(18,26,20,28,'h'); rect(7,28,9,29,'h')
# 菜园、红枫、竹林、坟、残碑、芦苇
rect(8,20,11,22,'v')
for p in [(12,2),(19,3),(6,6),(2,28),(11,17)]: g[p[1]][p[0]]='M'   # 半枯红枫
for p in [(20,20),(19,22),(21,7),(20,5)]: g[p[1]][p[0]]='B'
for p in [(21,29),(20,30),(19,30)]: g[p[1]][p[0]]='g'               # 溪边小坟
g[17][21]='s'; g[25][21]='s'                                       # 残碑
for p in [(22,16),(21,23),(22,27)]: g[p[1]][p[0]]='r'               # 芦苇
open('/tmp/vil/huaqiao.txt','w').write('\n'.join(''.join(r) for r in g))
L={'.':('地面',(74,66,52)),'=':('青石路',(122,116,104)),'Q':('石板广场',(140,128,106)),'R':('山石',(52,50,56)),'B':('竹林',(46,74,50)),
 'W':('溪流',(38,72,70)),'F':('瀑布',(90,140,150)),'H':('石桥',(150,150,140)),'L':('封路(未开放)',(140,40,40)),'P':('传送阵',(120,110,220)),
 'G':('南门(去荒野)',(200,150,60)),'X':('出生点',(90,220,120)),'S':('铁匠铺',(170,80,50)),'f':('炉火棚',(240,120,40)),'Y':('药铺',(90,150,80)),
 'y':('晒药竹匾',(170,190,90)),'C':('仓库(预留)',(120,100,80)),'h':('民房',(110,84,64)),'v':('菜园',(80,110,60)),'M':('半枯红枫',(150,50,40)),
 'T':('古树',(60,110,60)),'Z':('村长',(230,200,90)),'w':('水井',(110,150,200)),'g':('溪边小坟',(100,100,100)),'s':('残碑',(160,160,170)),'r':('芦苇',(150,150,90))}
SOLID=set('RBWFLSYChTwgsM')
C=24;ox,oy=60,70
im=Image.new('RGB',(ox+W*C+330,oy+H*C+40),(16,18,24));d=ImageDraw.Draw(im)
try: f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',15); fb=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',24)
except: f=fb=ImageFont.load_default()
d.text((ox,20),'华桥村 · 新版平面布局（30 列 × 32 行，北在上，南门出村）',fill=(230,200,120),font=fb)
for y in range(H):
    d.text((ox-30,oy+y*C+3),str(y),fill=(150,150,150),font=f)
    for x in range(W):
        c=g[y][x];col=L[c][1]
        d.rectangle([ox+x*C,oy+y*C,ox+x*C+C-1,oy+y*C+C-1],fill=col,outline=(30,30,36))
        if c in 'PGXZwTfysgrMLH' : d.text((ox+x*C+6,oy+y*C+2),c,fill=(10,10,10),font=f)
for x in range(0,W,2): d.text((ox+x*C+4,oy-22),str(x),fill=(150,150,150),font=f)
lx=ox+W*C+20;ly=oy
for k,(n,col) in L.items():
    d.rectangle([lx,ly,lx+18,ly+18],fill=col);d.text((lx+26,ly-1),k+'  '+n+('（挡路）' if k in SOLID else ''),fill=(220,220,220),font=f);ly+=24
im.save('/tmp/vil/华桥村_平面布局.png')
# 等距预览
TW,TH=32,16;Wd=(W+H)*TW//2+80;Hd=(W+H)*TH//2+120
iso=Image.new('RGB',(Wd,Hd),(10,10,14));di=ImageDraw.Draw(iso)
cx0=H*TW//2+40
for y in range(H):
    for x in range(W):
        c=g[y][x];col=L[c][1];sx=cx0+(x-y)*TW//2;sy=40+(x+y)*TH//2
        h=0 if c not in SOLID else (10 if c in 'Wg' else 22 if c in 'BMRT' else 30)
        if c in 'WF': h=0
        top=[(sx,sy-h),(sx+TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx-TW//2,sy+TH//2-h)]
        if h:
            dk=tuple(int(v*.6) for v in col)
            di.polygon([(sx-TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx,sy+TH),(sx-TW//2,sy+TH//2)],fill=dk)
            di.polygon([(sx,sy+TH-h),(sx+TW//2,sy+TH//2-h),(sx+TW//2,sy+TH//2),(sx,sy+TH)],fill=tuple(int(v*.45) for v in col))
        di.polygon(top,fill=col)
di.text((20,10),'华桥村 · 2:1 等距预览（色块示意）',fill=(230,200,120),font=fb)
iso.save('/tmp/vil/华桥村_等距预览.png')
# JS 数据
js='// 华桥村新版布局（局部坐标，北在上；接入时整体平移到 genHub 的村庄区域）\nconst VILLAGE_GRID=[\n'+',\n'.join("  '"+''.join(r)+"'" for r in g)+"\n];\nconst VILLAGE_LEGEND="+repr({k:v[0] for k,v in L.items()}).replace("'",'"')+";\nconst VILLAGE_SOLID='"+''.join(sorted(SOLID))+"';\n"
open('/tmp/vil/village_layout.js','w').write(js)
