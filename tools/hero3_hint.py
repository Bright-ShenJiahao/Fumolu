# 主角 v3 重出提示图：用刚出的图逐格当姿势参考（同一个角色），按斗笠宽度统一大小，标出要改的地方
import sys,glob,numpy as np;sys.path.insert(0,'tools')
from slice import magenta_fg
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],30)
FS=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],26)
DN=['朝右·正侧面！','朝右下','正面','朝右上(背)','背面']
C=512;FOOT=470;HAT=180
TRAIL={'B_斩重斩':[(1,1),(2,1)],'C_回旋斜斩':[(0,1),(1,1),(1,4),(2,1),(2,2),(2,4),(3,0),(3,1),(3,4),(4,1)],'E_挑刺':[(0,1),(1,1)]}
SHEETS=[('B_斩重斩',6,['斩1','斩2','斩3','重斩1','重斩2','重斩3']),('C_回旋斜斩',6,['回旋1','回旋2','回旋3','斜斩1','斜斩2','斜斩3']),
        ('D_跑步',6,[f'跑{i}' for i in range(1,7)]),('E_挑刺',6,['挑1','挑2','挑3','刺1','刺2','刺3']),('F_踹跳劈',7,['踹1','踹2','踹3','跳劈1','跳劈2','跳劈3','跳劈4'])]
def cells(f,Cn):
    a=np.array(Image.open(f'art/src/主角v3/{f}.webp').convert('RGB')).astype(int);k=magenta_fg(a);H,W=k.shape;out={}
    for r in range(5):
        for c in range(Cn):
            y0,y1,x0,x1=int(r*H/5),int((r+1)*H/5),int(c*W/Cn),int((c+1)*W/Cn);m=k[y0:y1,x0:x1]
            ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
            top=m[Y0:Y0+int((Y1-Y0)*.18)];hw=max(np.ptp(np.where(q)[0]) for q in top if q.any())
            im=np.dstack([a[y0+Y0:y0+Y1,x0+X0:x0+X1],m[Y0:Y1,X0:X1]*255]).astype(np.uint8);out[(r,c)]=(Image.fromarray(im,'RGBA'),hw)
    return out
for f,Cn,labs in SHEETS:
    cs=cells(f,Cn);med=np.median([h for _,h in cs.values()])
    o=Image.new('RGB',(Cn*C,5*C),(255,0,255));d=ImageDraw.Draw(o)
    for (r,c),(im,hw) in cs.items():
        hw=hw if abs(hw-med)<med*.12 else med;s=HAT/hw;im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
        if im.height>440:s2=440/im.height;im=im.resize((round(im.width*s2),440),Image.LANCZOS)
        if im.width>490:s2=490/im.width;im=im.resize((490,round(im.height*s2)),Image.LANCZOS)
        X=c*C+(C-im.width)//2;Y=r*C+FOOT-im.height;o.paste(im,(X,max(r*C+40,Y)),im)
        d.rectangle((c*C,r*C,c*C+C-1,r*C+C-1),outline=(0,0,0),width=3);d.line((c*C+20,r*C+FOOT,c*C+C-20,r*C+FOOT),fill=(0,160,255),width=3)
        d.text((c*C+10,r*C+6),f'{DN[r]} · {labs[c]}',font=F,fill=(0,0,0) if r else (200,0,0))
        if (r,c) in TRAIL.get(f,[]):
            d.rectangle((c*C+8,r*C+44,c*C+C-9,r*C+C-9),outline=(255,0,0),width=8);d.text((c*C+14,r*C+C-44),'删掉刀光，只画剑',font=FS,fill=(255,255,255),stroke_width=3,stroke_fill=(200,0,0))
        if r>=3:d.text((c*C+300,r*C+FOOT+6),'不要刀鞘',font=FS,fill=(255,255,255),stroke_width=3,stroke_fill=(200,0,0))
    o.save(f'art/src/提示图_v3重出_{f}.png');print(f,o.size,'斗笠中位',med)
