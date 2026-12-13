# 新画风主角（Characters.zip：2=铠甲版，3=紫披风版）→ 与 herohd/herorun/heromv 同帧号布局的三个 key
# 原图格子 256×256，顶部留 50，锚点 (128,220)。每帧按 alpha 裁边，记录锚点。输出 sprites/kg/<key>/ + sprites/<key>_full.js，再打图集。
import os,json,shutil,numpy as np
from PIL import Image
DIRS=['E','SE','S','NE','N'];SRC='art/src/新主角'
def cell(v,sheet,col,row):
    im=Image.open(f'{SRC}/{v}{sheet}.png').convert('RGBA');return im.crop((col*256,50+row*256,col*256+256,50+row*256+256)).resize((128,128),Image.LANCZOS)   # 缩一半：游戏里约 1:1 显示，图集小 4 倍
def build(key,v,plan):
    d=f'sprites/kg/{key}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);F={}
    for r,dn in enumerate(DIRS):
        for fi,(sheet,col) in enumerate(plan):
            c=cell(v,sheet,col,r);a=np.array(c)[...,3];ys,xs=np.where(a>40)
            x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            c.crop((x0,y0,x1,y1)).save(f'{d}/{dn}{fi}.png')
            F[dn+str(fi)]=[round((x1-x0)/3,3),round((y1-y0)/3,3),round((64-x0)/3,4),round((y1-110)/3,4)]
    open(f'sprites/{key}_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}':{'n':len(plan),'dirs':DIRS,'f':F}})+');')
for v,k in [('2','hsa'),('3','hsb')]:
    A=lambda c:('A',c);B=lambda c:('B',c);C=lambda c:('C',c);D=lambda c:('D',c);E=lambda c:('E',c)
    # 主 key：0-1 待机，2-7 跑，8-10 斩，11-13 重斩，14-16 回旋斩，17-19 斜斩，20-21 闪身
    build(k,v,[A(0),A(1),A(2),A(3),A(4),A(5),A(6),A(7),B(0),B(1),B(2),B(6),B(7),B(8),D(0),D(1),D(2),B(3),B(4),B(5),E(1),E(2)])
    build(k+'run',v,[A(2),A(3),A(4),A(5),A(6),A(7)])
    # 招式：挑 0-2、刺 3-5、踹 6-8、跳劈 9-11（腾空、劈下、落地）
    build(k+'mv',v,[C(0),C(1),C(2),C(3),C(4),C(5),C(6),C(7),C(8),D(4),D(5),D(6)])
# 站立身高（S0），用于算缩放
for k in ['hsa','hsb','herohd2']:
    im=Image.open(f'sprites/kg/{k}/S0.png');a=np.array(im)[...,3]>40;ys=np.where(a.any(1))[0];print(k,'身高',ys.max()-ys.min()+1)
