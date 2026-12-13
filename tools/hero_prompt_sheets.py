# 主角重出图的提示图：每格 512×512，5 行方向，人物用现有帧放大到约 400 高做姿势参考，格线+编号
import glob
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],30)
DIRS=['E','SE','S','NE','N'];DN={'E':'右','SE':'右下','S':'正面','NE':'右上(背)','N':'背面'}
C=512;FOOT=470
def sheet(name,cols,out):
    o=Image.new('RGB',(len(cols)*C,len(DIRS)*C),(255,0,255));d=ImageDraw.Draw(o)
    for r,dn in enumerate(DIRS):
        for j,(k,fr,lab) in enumerate(cols):
            im=Image.open(f'sprites/kg/{k}/{dn}{fr}.png').convert('RGBA');bb=im.getbbox();im=im.crop(bb)
            s=400/72;im=im.resize((round(im.width*s),round(im.height*s)),Image.NEAREST)
            x=j*C+(C-im.width)//2;y=r*C+FOOT-im.height;o.paste(im,(x,y),im)
            d.rectangle((j*C,r*C,j*C+C-1,r*C+C-1),outline=(0,0,0),width=3)
            d.line((j*C+20,r*C+FOOT,j*C+C-20,r*C+FOOT),fill=(0,160,255),width=3)
            d.text((j*C+10,r*C+8),f'{DN[dn]} · {lab}',font=F,fill=(0,0,0))
    o.save(out);print(out,o.size)
H='herohd2c'
sheet('A',[(H,0,'待机')]+[(H,i,f'走{i-1}') for i in range(2,8)],'art/src/提示图_重出_A_待机走路.png')
sheet('B',[(H,i,f'斩{i-7}') for i in (8,9,10)]+[(H,i,f'重斩{i-10}') for i in (11,12,13)],'art/src/提示图_重出_B_斩重斩.png')
sheet('C',[(H,i,f'回旋{i-13}') for i in (14,15,16)]+[(H,i,f'斜斩{i-16}') for i in (17,18,19)],'art/src/提示图_重出_C_回旋斜斩.png')
sheet('D',[('herorun2c',i,f'跑{i+1}') for i in range(6)],'art/src/提示图_重出_D_跑步.png')
sheet('E',[('heromv2c',i,n) for i,n in enumerate(['挑1','挑2','挑3','刺1','刺2','刺3'])],'art/src/提示图_重出_E_挑刺.png')
sheet('F',[('heromv2c',i,n) for i,n in [(6,'踹1'),(7,'踹2'),(8,'踹3'),(9,'跳劈1'),(10,'跳劈2'),(11,'跳劈3'),(12,'跳劈4')]],'art/src/提示图_重出_F_踹跳劈.png')
