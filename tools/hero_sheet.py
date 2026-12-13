# 主角现状总览图：每个 key 一张，行=方向，列=帧号；标注用途、锚点（红点）、地面线
import sys,json,re,glob
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],15);FB=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],20)
DIRS=['E','SE','S','NE','N'];DN={'E':'右','SE':'右下','S':'下','NE':'右上','N':'上'}
def meta(k):
    f=[x for x in glob.glob('sprites/*_full.js') if f'"kg/{k}"' in open(x).read()][0]
    return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f).read(),re.S).group(1))[f'kg/{k}']
def sheet(k,labels,title,out,Z=2):
    M=meta(k);n=M['n'];CW,CH=64*Z//1,96*Z//1
    o=Image.new('RGB',(70+n*CW,60+len(DIRS)*CH+10),(70,66,62));d=ImageDraw.Draw(o);d.text((10,8),title,font=FB,fill=(255,230,170))
    for j in range(n):d.text((70+j*CW+4,36),f'{j} {labels[j]}',font=F,fill=(230,230,230))
    for r,dn in enumerate(DIRS):
        y0=60+r*CH;d.text((8,y0+CH//2-10),DN[dn],font=FB,fill=(230,230,230));gy=y0+CH-14
        d.line((70,gy,70+n*CW,gy),fill=(110,105,98))
        for j in range(n):
            try:im=Image.open(f'sprites/kg/{k}/{dn}{j}.png').convert('RGBA')
            except:continue
            w,h,ax,dy=[v*3 for v in M['f'][f'{dn}{j}']];im=im.resize((im.width*Z,im.height*Z),0)
            cx=70+j*CW+CW//2;X=int(cx-ax*Z);Y=int(gy-im.height+dy*Z);o.paste(im,(X,Y),im)
            d.ellipse((cx-2,gy-2,cx+2,gy+2),fill=(255,60,60))
            d.text((70+j*CW+3,y0+2),f'{im.height//Z}',font=F,fill=(150,200,255))
    o.save(out);print(out,o.size)
L1=['待机','待机2','走1','走2','走3','走4','走5','走6','斩1','斩2','斩3','重1','重2','重3','旋1','旋2','旋3','斜1','斜2','斜3','格1','格2']
sheet('herohd2c',L1,'主角 herohd2c：待机/走路/三连斩/回旋/格挡（红点=锚点，蓝字=帧高 px）','/tmp/主角现状_1基础.png')
sheet('herorun2c',[f'跑{i+1}' for i in range(6)],'主角 herorun2c：跑步 6 帧','/tmp/主角现状_2跑步.png')
sheet('heromv2c',['挑1','挑2','挑3','刺1','刺2','刺3','踹1','踹2','踹3','跳1','跳2','跳3','跳4'],'主角 heromv2c：挑/刺/踹/跳劈','/tmp/主角现状_3招式.png')
