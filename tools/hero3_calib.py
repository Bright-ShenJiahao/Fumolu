# 主角 v3 校准图：全部帧按游戏比例画在格子里，红线=左右基准（腰带中心），蓝线=脚底，绿线=守卫身高
import json,re,sys
from PIL import Image,ImageDraw,ImageFont
import glob
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],13)
DIRS=['E','SE','S','NE','N'];Z=2.0;K=float(open('/tmp/ksc').read())*2*.8*Z
gb=Image.open('sprites/kg/guard_dao2/S0.png').getbbox();GH=(gb[3]-gb[1])*.8*Z
def meta(k):return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f'sprites/{k}_full.js').read(),re.S).group(1))[f'kg/{k}']['f']
cols=[('hero3',i,n) for i,n in enumerate(['待','待','走1','走2','走3','走4','走5','走6','斩1','斩2','斩3','重1','重2','重3','旋1','旋2','旋3','斜1','斜2','斜3'])]+[('hero3run',i,f'跑{i+1}') for i in range(6)]+[('hero3mv',i,n) for i,n in enumerate(['挑1','挑2','挑3','刺1','刺2','刺3','踹1','踹2','踹3','跳1','跳2','跳3','跳4'])]
CW,CH=120,170;o=Image.new('RGB',(len(cols)*CW,len(DIRS)*CH+20),(54,46,40));d=ImageDraw.Draw(o);MM={}
for j,(k,f,n) in enumerate(cols):
    MM.setdefault(k,meta(k));d.text((j*CW+4,2),n,font=F,fill='white')
    for r,dn in enumerate(DIRS):
        w,h,ax,dy,m=MM[k][f'{dn}{f}'];im=Image.open(f'sprites/kg/{k}/{dn}{f}.png');s=K*m
        sm=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
        cx=j*CW+CW//2;gy=20+r*CH+CH-12
        d.line((cx,gy-CH+14,cx,gy+8),fill=(200,40,40));d.line((j*CW+4,gy,j*CW+CW-4,gy),fill=(40,160,255));d.line((j*CW+4,gy-GH,j*CW+CW-4,gy-GH),fill=(60,200,90))
        o.paste(sm,(round(cx-ax*3*s),round(gy-sm.height+dy*3*s)),sm)
o.save(sys.argv[1] if len(sys.argv)>1 else '/home/claude/校准.png');print(o.size)
