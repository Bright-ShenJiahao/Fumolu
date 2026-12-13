# 第四轮提示图：灰色剪影（只给姿势和剑的位置，不给服装细节，避免 AI 抄到刀鞘）
import json,re,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],30)
C=512;FOOT=470;DN={'E':'朝右·完全正侧面','NE':'朝右上(背)','N':'背面'}
def meta(k):return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f'sprites/{k}_full.js').read(),re.S).group(1))[f'kg/{k}']['f']
def sil(im):
    a=np.array(im.convert('RGBA')).astype(int);m=a[...,3]>0;bright=m&(a[...,:3].min(-1)>140)
    body=ndimage.binary_opening(m&~bright,np.ones((9,9)))   # 去掉细棍（刀鞘）这类细条
    lab,n=ndimage.label(body)
    if n:sz=ndimage.sum(body,lab,range(1,n+1));body=lab==(np.argmax(sz)+1)
    body=ndimage.binary_fill_holes(ndimage.binary_closing(body,np.ones((5,5))))
    sw=ndimage.binary_dilation(bright,iterations=1)&~body;lab,n=ndimage.label(sw)
    if n:sz=ndimage.sum(sw,lab,range(1,n+1));sw=np.isin(lab,[i+1 for i in range(n) if sz[i]>=120])
    o=np.zeros_like(a,dtype=np.uint8);o[body]=(95,95,105,255);o[sw]=(235,235,240,255);return Image.fromarray(o)
def sheet(name,rows,cols):
    o=Image.new('RGB',(len(cols)*C,len(rows)*C),(255,0,255));d=ImageDraw.Draw(o)
    for ri,dn in enumerate(rows):
        for ci,(k,f,lab) in enumerate(cols):
            M=meta(k);w,h,ax,dy,m=M[f'{dn}{f}'];im=sil(Image.open(f'sprites/kg/{k}/{dn}{f}.png'))
            s=m*1.25;im2=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
            x=ci*C+256-round(ax*3*s);y=ri*C+FOOT-im2.height+round(dy*3*s);o.paste(im2,(x,max(ri*C+40,y)),im2)
            d.rectangle((ci*C,ri*C,ci*C+C-1,ri*C+C-1),outline=(0,0,0),width=3);d.line((ci*C+20,ri*C+FOOT,ci*C+C-20,ri*C+FOOT),fill=(0,160,255),width=3)
            d.text((ci*C+10,ri*C+6),f'{DN[dn]} · {lab}',font=F,fill=(200,0,0) if dn=='E' else (0,0,0))
    o.save(f'art/src/提示图_剪影_{name}.png');print(name,o.size)
sheet('C_回旋斜斩',['E','NE','N'],[('hero3',i,n) for i,n in zip(range(14,20),['回旋1','回旋2','回旋3','斜斩1','斜斩2','斜斩3'])])
sheet('D_跑步',['NE','N'],[('hero3run',i,f'跑{i+1}') for i in range(6)])
sheet('E_挑刺',['E','NE','N'],[('hero3mv',i,n) for i,n in zip(range(6),['挑1','挑2','挑3','刺1','刺2','刺3'])])
sheet('F_踹跳劈',['NE','N'],[('hero3mv',i,n) for i,n in zip(range(6,13),['踹1','踹2','踹3','跳劈1','跳劈2','跳劈3','跳劈4'])])
