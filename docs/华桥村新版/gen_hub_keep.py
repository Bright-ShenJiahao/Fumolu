from PIL import Image, ImageDraw, ImageFont
MW,MH=48,84
g=[['.']*MW for _ in range(MH)]
def rect(x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if 0<=x<MW and 0<=y<MH: g[y][x]=c
# 村外围：保持现有 X0=10..33, Y0=8..35 为村内；其余上半部为山石/竹林
for y in range(0,38):
    for x in range(MW):
        if x<10 or x>33 or y<8 or y>35: g[y][x]='R' if (x+y)%4 else 'B'
# 未来区域（溪东，现为封闭）
rect(37,10,46,33,'U')
# 南门（数据坐标的南 = 屏幕翻转后通往右上荒野）
rect(21,35,22,37,'G')
# 现有道路：南北主路、东西路、篝火广场（保持原坐标）
rect(21,11,22,34,'=');rect(14,20,29,21,'=');rect(18,18,25,23,'Q')
g[20][21]='O'   # 篝火（原位）
g[21][23]='Z'   # 村长（23.6,21.4）
g[26][25]='w'   # 水井（原位）
# 建筑（原位）
rect(13,16,14,17,'S');g[18][12]='f'          # 铁匠铺
rect(28,16,29,17,'Y');g[18][30]='y'          # 药铺
rect(28,29,29,30,'C')                        # 粮仓（原位，可改仓库）
rect(13,26,14,27,'b')                        # 烧毁民房（保留：劫后痕迹）
rect(28,22,29,23,'h');rect(14,22,15,23,'h')  # 民房
rect(19,29,23,32,'P')                        # 传送阵（rooms[0]=19,29,5x4）
g[33][21]='X'                                # 出生点附近
# 新增：瀑布+溪流（东北角落下，沿东墙南流，出村后进入荒野东侧）
rect(30,8,33,9,'F')
pts=[(31,10),(32,14),(31,18),(31,22),(32,26),(31,30),(32,35)]
for (x,y),(x2,y2) in zip(pts,pts[1:]):
    n=max(abs(x2-x),abs(y2-y))*4
    for k in range(n+1):
        cx=round(x+(x2-x)*k/n);cy=round(y+(y2-y)*k/n)
        for dx in (0,1,2): rect(cx+dx,cy,cx+dx,cy,'W')
# 石桥：东西路东端跨溪，桥头封路通往未来区域
rect(30,20,35,21,'H');rect(36,20,36,21,'L')
# 东墙打开到溪流（溪流本身挡路）
# 溪流出村进入荒野东侧，流到一半汇成水塘
for y in range(36,62): rect(41,y,43,y,'W') if y>40 else rect(32+ (y-36)*2 if y<=40 else 41,y,34+(y-36)*2 if y<=40 else 43,y,'W')
rect(39,60,45,64,'W')
# 暗黑点缀
for p in [(11,9),(32,33),(11,33),(16,12),(26,12)]: g[p[1]][p[0]]='M'
for p in [(30,24),(30,28),(30,13)]: g[p[1]][p[0]]='r'
g[33][29]='s'; g[34][30]='g'; g[34][28]='g'
rect(16,12,19,13,'v')    # 菜园
g[19][16]='T'            # 古树（篝火西）
# 荒野（随机生成区，示意）
for y in range(38,MH):
    for x in range(MW):
        if g[y][x]=='.': g[y][x]='~'
rect(0,38,1,MH-1,'R');rect(46,38,47,MH-1,'R');rect(0,MH-2,MW-1,MH-1,'R')
# 地宫入口（示意：荒野最深处）
rect(21,74,24,77,'D')
L={'.':('村内地面',(74,66,52)),'=':('青石路（原有）',(122,116,104)),'Q':('篝火广场（原有）',(140,128,106)),'R':('山石边界',(52,50,56)),'B':('竹林边界',(46,74,50)),
 'W':('溪流/水塘（新）',(38,72,70)),'F':('瀑布（新）',(90,140,150)),'H':('石桥（新）',(150,150,140)),'L':('封路·未开放',(140,40,40)),'U':('未来区域（现封闭）',(60,40,60)),
 'G':('南门→荒野',(200,150,60)),'P':('传送阵（原位）',(120,110,220)),'X':('出生点',(90,220,120)),'S':('铁匠铺（原位）',(170,80,50)),'f':('炉火棚（新）',(240,120,40)),
 'Y':('药铺（原位）',(90,150,80)),'y':('晒药竹匾（新）',(170,190,90)),'C':('粮仓（原位）',(120,100,80)),'b':('烧毁民房（原位）',(70,50,40)),'h':('民房（原位）',(110,84,64)),
 'O':('篝火（原位）',(240,160,60)),'Z':('村长（原位）',(230,200,90)),'w':('水井（原位）',(110,150,200)),'T':('古树（新）',(60,110,60)),'v':('菜园（新）',(80,110,60)),
 'M':('半枯红枫（新）',(150,50,40)),'r':('芦苇（新）',(150,150,90)),'s':('残碑（新）',(160,160,170)),'g':('溪边小坟（新）',(100,100,100)),
 '~':('荒野（随机生成，不变）',(58,52,44)),'D':('地宫入口（示意）',(200,60,60))}
C=14;ox,oy=50,70
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',13);fb=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
im=Image.new('RGB',(ox+MW*C+300,oy+MH*C+30),(16,18,24));d=ImageDraw.Draw(im)
d.text((ox,15),'华桥村+荒野 · 数据坐标（48×84，村在上；游戏里上下翻转后村在左下）',fill=(230,200,120),font=fb)
for y in range(MH):
    if y%4==0: d.text((ox-28,oy+y*C),str(y),fill=(150,150,150),font=f)
    for x in range(MW):
        c=g[y][x];d.rectangle([ox+x*C,oy+y*C,ox+x*C+C-1,oy+y*C+C-1],fill=L[c][1],outline=(28,28,34))
for x in range(0,MW,4): d.text((ox+x*C,oy-18),str(x),fill=(150,150,150),font=f)
d.rectangle([ox+10*C,oy+8*C,ox+34*C,oy+36*C],outline=(255,220,120),width=2)
lx=ox+MW*C+16;ly=oy
for k,(n,col) in L.items():
    d.rectangle([lx,ly,lx+14,ly+14],fill=col);d.text((lx+20,ly-2),k+' '+n,fill=(220,220,220),font=f);ly+=20
im.save('/tmp/vil/华桥村_含荒野_数据坐标.png')
# 等距预览（翻转后：村在左下）
SOLID=set('RBWFLSYCbhTwgsMUOD')
TW,TH=20,10;W,H=MW,MH
iso=Image.new('RGB',((W+H)*TW//2+60,(W+H)*TH//2+100),(10,10,14));di=ImageDraw.Draw(iso);cx0=H*TW//2+30
for y in range(H):
  for x in range(W):
    c=g[MH-1-y][x];col=L[c][1];sx=cx0+(x-y)*TW//2;sy=50+(x+y)*TH//2
    h=0 if c not in SOLID or c in 'WFU' else (14 if c in 'RBMT' else 20)
    if h:
      di.polygon([(sx-TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx,sy+TH),(sx-TW//2,sy+TH//2)],fill=tuple(int(v*.6) for v in col))
      di.polygon([(sx,sy+TH-h),(sx+TW//2,sy+TH//2-h),(sx+TW//2,sy+TH//2),(sx,sy+TH)],fill=tuple(int(v*.45) for v in col))
    di.polygon([(sx,sy-h),(sx+TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx-TW//2,sy+TH//2-h)],fill=col)
di.text((20,10),'游戏视角等距预览（上下翻转后：村在左下，荒野向右上延伸）',fill=(230,200,120),font=fb)
iso.save('/tmp/vil/华桥村_含荒野_等距预览.png')
open('/tmp/vil/hub_grid.txt','w').write('\n'.join(''.join(r) for r in g))
