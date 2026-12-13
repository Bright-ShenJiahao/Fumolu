# 主角 v3 第三轮补图提示图：从现在游戏里的 hero3 帧取姿势（按单帧倍数统一大小），只放需要重出的行
import json,re,glob
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],30);FS=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],26)
C=512;FOOT=470;DN={'E':'朝右·正侧面！','SE':'朝右下','S':'正面','NE':'朝右上(背)','N':'背面'}
def meta(k):
    t=open(f'sprites/{k}_full.js').read();return json.loads(re.search(r',(\{.*\})\);?\s*$',t,re.S).group(1))[f'kg/{k}']['f']
REFH=None
def sheet(name,rows,cols,notes):
    global REFH
    o=Image.new('RGB',(len(cols)*C,len(rows)*C),(255,0,255));d=ImageDraw.Draw(o)
    for ri,dn in enumerate(rows):
        for ci,(k,f,lab) in enumerate(cols):
            M=meta(k);w,h,ax,dy,m=M[f'{dn}{f}'];im=Image.open(f'sprites/kg/{k}/{dn}{f}.png')
            s=m*1.45;im2=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
            x=ci*C+256-round(ax*3*s);y=ri*C+FOOT-im2.height+round(dy*3*s);o.paste(im2,(x,max(ri*C+40,y)),im2)
            d.rectangle((ci*C,ri*C,ci*C+C-1,ri*C+C-1),outline=(0,0,0),width=3);d.line((ci*C+20,ri*C+FOOT,ci*C+C-20,ri*C+FOOT),fill=(0,160,255),width=3)
            d.text((ci*C+10,ri*C+6),f'{DN[dn]} · {lab}',font=F,fill=(200,0,0) if dn=='E' else (0,0,0))
            for t_,cond in notes:
                if cond(dn,ci):d.text((ci*C+12,ri*C+C-40),t_,font=FS,fill=(255,255,255),stroke_width=3,stroke_fill=(200,0,0))
    o.save(f'art/src/提示图_v3补_{name}.png');print(name,o.size)
D5=['E','SE','S','NE','N'];BACK=lambda dn,ci:dn in('NE','N')
sheet('A_待机走路',D5,[('hero3',0,'待机')]+[('hero3',i,f'走{i-1}') for i in range(2,8)],[('剑六帧角度一样，腿明显交替',lambda dn,ci:ci>0)])
sheet('B_斩重斩',['E','NE','N'],[('hero3',i,n) for i,n in zip(range(8,14),['斩1','斩2','斩3','重斩1','重斩2','重斩3'])],[('不要刀鞘',BACK)])
sheet('C_回旋斜斩',['E','NE','N'],[('hero3',i,n) for i,n in zip(range(14,20),['回旋1','回旋2','回旋3','斜斩1','斜斩2','斜斩3'])],[('不要刀鞘',BACK)])
sheet('D_跑步',['NE','N'],[('hero3run',i,f'跑{i+1}') for i in range(6)],[('不要刀鞘',BACK)])
sheet('E_挑刺',['E','NE','N'],[('hero3mv',i,n) for i,n in zip(range(6),['挑1','挑2','挑3','刺1','刺2','刺3'])],[('不要刀鞘',BACK)])
sheet('F_踹跳劈',['NE','N'],[('hero3mv',i,n) for i,n in zip(range(6,13),['踹1','踹2','踹3','跳劈1','跳劈2','跳劈3','跳劈4'])],[('不要刀鞘',BACK)])
