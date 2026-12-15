from PIL import Image, ImageDraw, ImageFont
import random
random.seed(7)
MW,MH=48,84
g=[['.']*MW for _ in range(MH)]
def rect(x0,y0,x1,y1,c,only=None):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if 0<=x<MW and 0<=y<MH and (only is None or g[y][x] in only): g[y][x]=c
def line(pts,w,c,only=None):
    for (x,y),(x2,y2) in zip(pts,pts[1:]):
        n=max(abs(x2-x),abs(y2-y))*3 or 1
        for k in range(n+1):
            cx=round(x+(x2-x)*k/n);cy=round(y+(y2-y)*k/n)
            rect(cx,cy,cx+w-1,cy,c,only) if abs(x2-x)<=abs(y2-y) else rect(cx,cy,cx,cy+w-1,c,only)
# ===== 村（数据坐标上半；保持原位）=====
for y in range(0,38):
    for x in range(MW):
        if x<10 or x>33 or y<8 or y>35: g[y][x]='R' if (x*3+y)%5 else 'B'
rect(37,10,46,33,'U')
rect(21,11,22,34,'=');rect(14,20,29,21,'=');rect(18,18,25,23,'Q')
g[20][21]='O';g[21][23]='Z';g[26][25]='w'
rect(13,16,14,17,'S');g[18][12]='f';rect(28,16,29,17,'Y');g[18][30]='y'
rect(28,29,29,30,'C');rect(13,26,14,27,'b');rect(28,22,29,23,'h');rect(14,22,15,23,'h')
rect(19,29,23,32,'P');g[33][21]='X';rect(16,12,19,13,'v');g[19][16]='T'
for p in [(11,9),(11,33),(16,10),(26,12)]: g[p[1]][p[0]]='M'
# 南门
rect(21,35,22,37,'G')
# ===== 荒野（固定）=====
OY=38
for y in range(OY,MH):
    for x in range(MW): g[y][x]='~'
rect(0,OY,1,MH-1,'R');rect(46,OY,47,MH-1,'R');rect(0,MH-2,MW-1,MH-1,'R')
# 尽头山崖 + 瀑布（屏幕右上方，正面朝镜头）
rect(34,78,45,81,'R');rect(38,78,42,81,'F')
# 溪流：瀑布 → 荒野东侧 → 村东墙 → 村内东北角水塘（近镜头一侧，水面平）
river=[(39,77),(38,70),(40,63),(38,56),(39,49),(37,43),(34,38),(32,34),(31,28),(32,22),(31,16),(31,12)]
line(river,3,'W')
rect(29,8,33,12,'W')            # 水塘
for y in range(8,36):
    for x in range(30,34):
        pass
# 石桥（东西路东端）+ 封路
rect(30,20,35,21,'H');rect(36,20,36,21,'L')
# 主路（出村 → 地宫入口），宽 2
road=[(21,37),(21,44),(15,50),(15,58),(22,64),(28,70),(31,74)]
line(road,2,'=',only='~')
side1=[(15,52),(8,52),(8,60)];line(side1,2,'=',only='~')
side2=[(22,64),(30,58),(30,48)];line(side2,2,'=',only='~')
# 地宫入口（坑）
rect(30,74,33,77,'D')
# 怪物房（7 个，固定）
rooms=[(17,40,7,5,'怪1'),(5,46,8,6,'怪2'),(24,46,8,6,'怪3'),(4,57,8,6,'怪4'),(17,58,9,6,'怪5'),(25,66,8,6,'怪6'),(8,68,9,7,'怪7')]
for (x,y,w,h,n) in rooms: rect(x,y,x+w-1,y+h-1,'A',only='~=')
# 烧毁民房 11 座（2x2，挡路）
houses=[(26,41),(12,44),(3,53),(13,55),(27,53),(9,63),(20,70),(4,74),(14,77),(24,78),(34,66)]
for (x,y) in houses: rect(x,y,x+1,y+1,'b',only='~')
# 坟墓：5 群×5 + 14 散（纯装饰，不挡路）
cl=[(30,43),(7,49),(20,53),(11,72),(28,61)]
for cx,cy in cl:
    for k in range(5):
        x=cx+random.randint(-2,2);y=cy+random.randint(-1,1)
        if g[y][x]=='~': g[y][x]='g'
n=0
while n<14:
    x=random.randint(3,35);y=random.randint(40,79)
    if g[y][x]=='~': g[y][x]='g';n+=1
# 枯树、残碑、芦苇
for p in [(3,41),(33,40),(19,48),(2,66),(35,72),(18,80),(6,80)]:
    if g[p[1]][p[0]]=='~': g[p[1]][p[0]]='M'
for y in range(40,77,6):
    for x in (36,43):
        if g[y][x]=='~': g[y][x]='r'
L={'.':('村内地面',(74,66,52)),'=':('道路',(122,116,104)),'Q':('篝火广场（原有）',(140,128,106)),'R':('山石边界',(52,50,56)),'B':('竹林边界',(46,74,50)),
 'W':('溪流/水塘',(38,72,70)),'F':('瀑布（尽头，朝镜头）',(90,140,150)),'H':('石桥',(150,150,140)),'L':('封路·未开放',(140,40,40)),'U':('未来区域（封闭）',(60,40,60)),
 'G':('南门→荒野',(200,150,60)),'P':('传送阵（原位）',(120,110,220)),'X':('出生点',(90,220,120)),'S':('铁匠铺（原位）',(170,80,50)),'f':('炉火棚',(240,120,40)),
 'Y':('药铺（原位）',(90,150,80)),'y':('晒药竹匾',(170,190,90)),'C':('粮仓（原位）',(120,100,80)),'b':('烧毁民房（挡路）',(70,50,40)),'h':('民房（原位）',(110,84,64)),
 'O':('篝火（原位）',(240,160,60)),'Z':('村长（原位）',(230,200,90)),'w':('水井（原位）',(110,150,200)),'T':('古树',(60,110,60)),'v':('菜园',(80,110,60)),
 'M':('枯树/半枯红枫',(150,50,40)),'r':('芦苇',(150,150,90)),'g':('坟墓（装饰，不挡路）',(120,120,120)),
 '~':('荒野地面',(58,52,44)),'A':('怪物房（固定刷怪）',(90,60,50)),'D':('地宫入口',(220,60,60))}
SOLID='RBWFLSYCbhTwMUO'
C=14;ox,oy=50,70
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',13);fb=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
im=Image.new('RGB',(ox+MW*C+300,oy+MH*C+30),(16,18,24));d=ImageDraw.Draw(im)
d.text((ox,15),'华桥村+荒野 固定地图 · 数据坐标 48×84（游戏中上下翻转：村在左下）',fill=(230,200,120),font=fb)
for y in range(MH):
    if y%4==0: d.text((ox-28,oy+y*C),str(y),fill=(150,150,150),font=f)
    for x in range(MW):
        c=g[y][x];d.rectangle([ox+x*C,oy+y*C,ox+x*C+C-1,oy+y*C+C-1],fill=L[c][1],outline=(28,28,34))
for x in range(0,MW,4): d.text((ox+x*C,oy-18),str(x),fill=(150,150,150),font=f)
for (x,y,w,h,n) in rooms: d.text((ox+x*C+3,oy+y*C+2),n,fill=(255,220,180),font=f)
d.rectangle([ox+10*C,oy+8*C,ox+34*C,oy+36*C],outline=(255,220,120),width=2)
lx=ox+MW*C+16;ly=oy
for k,(n,col) in L.items():
    d.rectangle([lx,ly,lx+14,ly+14],fill=col);d.text((lx+20,ly-2),k+' '+n,fill=(220,220,220),font=f);ly+=20
im.save('/tmp/vil/固定地图_数据坐标.png')
TW,TH=20,10;W,H=MW,MH
iso=Image.new('RGB',((W+H)*TW//2+60,(W+H)*TH//2+100),(10,10,14));di=ImageDraw.Draw(iso);cx0=H*TW//2+30
for y in range(H):
  for x in range(W):
    c=g[MH-1-y][x];col=L[c][1];sx=cx0+(x-y)*TW//2;sy=50+(x+y)*TH//2
    h=0 if c not in SOLID or c in 'WU' else (40 if c=='F' else 14 if c in 'RBMT' else 20)
    if h:
      di.polygon([(sx-TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx,sy+TH),(sx-TW//2,sy+TH//2)],fill=tuple(int(v*.6) for v in col))
      di.polygon([(sx,sy+TH-h),(sx+TW//2,sy+TH//2-h),(sx+TW//2,sy+TH//2),(sx,sy+TH)],fill=tuple(int(v*.45) for v in col))
    di.polygon([(sx,sy-h),(sx+TW//2,sy+TH//2-h),(sx,sy+TH-h),(sx-TW//2,sy+TH//2-h)],fill=col)
di.text((20,10),'游戏视角等距预览：村在左下，荒野向右上，尽头是瀑布与地宫入口',fill=(230,200,120),font=fb)
iso.save('/tmp/vil/固定地图_等距预览.png')
open('/tmp/vil/fixed_grid.txt','w').write('\n'.join(''.join(r) for r in g))
js='// 华桥村+荒野固定地图（数据坐标 48x84，行0在上=村北；genHub 之后仍按现有 flipHub 上下翻转）\nconst HUB_GRID=[\n'+',\n'.join("  '"+''.join(r)+"'" for r in g)+"\n];\nconst HUB_SOLID='"+SOLID+"';\nconst HUB_ROOMS="+str([[x,y,w,h] for (x,y,w,h,n) in rooms])+";\n"
open('/tmp/vil/hub_fixed.js','w').write(js)
