# 主角 v3 正式切图：A/A补/B~F（第二轮）原尺寸存 → hero3 / hero3run / hero3mv
# 不缩放图片；每帧按斗笠宽度算一个显示倍数写进 meta 第 5 项（游戏绘制时乘上），解决 AI 出图大小不一。
import sys,os,glob,shutil,json,numpy as np;sys.path.insert(0,'tools')
from slice import magenta_fg
from PIL import Image
from scipy import ndimage
DIRS=['E','SE','S','NE','N'];S='art/src/主角v3/'
SH={'A':(S+'A_待机走路.webp',5,7),'A2':(S+'A补_朝右正侧面.webp',1,7),'B':(S+'r2/B.webp',5,6),'C':(S+'r2/C.webp',5,6),'D':(S+'r2/D.webp',5,6),'E':(S+'r2/E.webp',5,6),'F':(S+'r2/F.webp',5,7),'A3':(S+'r3/A.webp',5,7),'B3':(S+'r3/B.webp',3,6)}
# 第三轮替换：(原图, 方向行) → (新图, 行)
OVR={('A',0):('A3',0),('A',1):('A3',1),('A',2):('A3',2),('B',0):('B3',0),('B',3):('B3',1),('B',4):('B3',2)}
CACHE={}
def sheet(n):
    if n in CACHE:return CACHE[n]
    p,R,C=SH[n];a=np.array(Image.open(p).convert('RGB')).astype(int);k=magenta_fg(a);H,W=k.shape;cells={}
    for r in range(R):
        for c in range(C):
            y0,y1,x0,x1=int(r*H/R),int((r+1)*H/R),int(c*W/C),int((c+1)*W/C);m=k[y0:y1,x0:x1].copy()
            lab,nn=ndimage.label(ndimage.binary_dilation(m,iterations=3));sz=ndimage.sum(m,lab,range(1,nn+1))
            keep=np.isin(lab,[i+1 for i in range(nn) if sz[i]>=max(300,sz.max()*.02)]);m&=keep
            cells[(r,c)]=(a[y0:y1,x0:x1],m)
    # 每行脚底线：各格「靴底」（最低的成片深色像素，不算剑尖）的中位数，跳起的帧不影响
    foot={r:int(np.median([boot(*cells[(r,c)]) for c in range(C)])) for r in range(R)}
    CACHE[n]=(cells,foot);return CACHE[n]
def boot(rgb,m):
    dark=m&(rgb.max(-1)<95);rows=np.where(dark.sum(1)>=4)[0];return rows.max() if len(rows) else np.where(m.any(1))[0].max()
def torso(rgb,m):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2];red=m&(r>100)&(r>g*1.9)&(r>b*1.6)
    hat=m&(r>120)&(g>85)&(b<120)&(r>g)&(g>b+15)
    if red.sum()<15 or hat.sum()<50:return None
    lab,nn=ndimage.label(hat);sz=ndimage.sum(hat,lab,range(1,nn+1));hm=lab==(np.argmax(sz)+1)
    return float(np.median(np.where(red)[0])-np.where(hm.any(1))[0].min())
def beltx(rgb,m):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2];red=m&(r>100)&(r>g*1.9)&(r>b*1.6)
    return float(np.median(np.where(red)[1])) if red.sum()>=15 else None
def hatw(rgb,m):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2];h=m&(r>120)&(g>85)&(b<120)&(r>g)&(g>b+15)
    lab,nn=ndimage.label(h)
    if nn==0:return None
    sz=ndimage.sum(h,lab,range(1,nn+1));hm=lab==(np.argmax(sz)+1);return float(np.sqrt(hm.sum())*2.2),hm   # 斗笠大小：用面积开方（比宽度抗遮挡）
def frame(n,r,c,body_anchor):
    cells,foot=sheet(n);rgb,m=cells[(r,c)]
    ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;pad=4
    o=np.zeros((Y1-Y0+pad*2,X1-X0+pad*2,4),np.uint8);o[pad:-pad,pad:-pad,:3]=rgb[Y0:Y1,X0:X1];o[pad:-pad,pad:-pad,3]=m[Y0:Y1,X0:X1]*255
    hw=hatw(rgb,m);hx=None
    bx=beltx(rgb,m)
    if bx is not None:hx=bx-X0+pad          # 左右基准：红腰带中心（所有动作都在身体中间、最稳定）
    elif hw:w,hm=hw;hx=np.median(np.where(hm)[1])-X0+pad
    else:
        sub=m[Y0+int((Y1-Y0)*.25):Y0+int((Y1-Y0)*.8),X0:X1];q=rgb[Y0+int((Y1-Y0)*.25):Y0+int((Y1-Y0)*.8),X0:X1];bright=q.min(-1)>150
        hx=np.median(np.where(sub&~bright)[1])+pad
    dy=(Y1-1-foot[r])+pad          # 图底在脚底线下方多少（跳起时为负）
    return o,torso(rgb,m),hx,dy   # 第 2 项：尺寸量（斗笠顶→腰带）
PLAN={'hero3':[('A',0,False),('A',0,False)]+[('A',c,False) for c in range(1,7)]+[('B',c,True) for c in range(6)]+[('C',c,True) for c in range(6)]+[('A',0,False),('A',0,False)],
      'hero3run':[('D',c,False) for c in range(6)],
      'hero3mv':[('E',c,True) for c in range(6)]+[('F',c,True) for c in range(7)]}
ref=None;out={}
TREF=np.median([frame('A3',2,c,False)[1] for c in range(7)]);HREF0=TREF
for key,pl in PLAN.items():
    d=f'sprites/kg/{key}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);F={}
    for ri,dn in enumerate(DIRS):
        fr=[]
        for i,(n,c,ba) in enumerate(pl):
            n2,r2=OVR.get((n,ri),(n,ri))
            o,hw,hx,dy=frame(n2,r2,c,ba);fr.append((i,o,hw,hx,dy,(n2,r2)))
        def rmed(g):
            n_,r_=g;R_,C_=SH[n_][1],SH[n_][2];v=[frame(n_,r_,c,False)[1] for c in range(C_)];v=[x for x in v if x and x>90]
            if n_=='D':v=[]   # 跑步前倾会缩短「斗笠→腰带」，跑步整张图用同一个值
            if not v:v=[x for rr in range(R_) for x in [frame(n_,rr,c,False)[1] for c in range(C_)] if x and x>90]   # 整行量不到（背面腰带被挡）就用整张图
            return float(np.median(v))
        MED={g:rmed(g) for g in set(f[5] for f in fr)}
        for i,o,hw,hx,dy,g in fr:
            m_=MED[g];h=m_ if g[0] in ('A','A2','A3','D') else (hw if hw and abs(hw-m_)<m_*.12 else m_)   # 尺寸量=斗笠顶→腰带；待机/走路/跑步整行一个值
            Image.fromarray(o).save(f'{d}/{dn}{i}.png');F[f'{dn}{i}']=[o.shape[1]/3,o.shape[0]/3,hx/3,dy/3,float(h)]
    out[key]=F
# 斗笠宽度基准 = 正面待机 S0；倍数 = 基准/本帧斗笠宽
HREF=HREF0
for key,F in out.items():
    for nm,v in F.items():v[4]=round(HREF/v[4],4);v[:4]=[round(x,4) for x in v[:4]]
    n=len([k for k in F if k.startswith('S')])
    open(f'sprites/{key}_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps({f'kg/{key}':{'n':n,'dirs':DIRS,'f':F}})+');')
s0=Image.open('sprites/kg/hero3/S0.png');gb=Image.open('sprites/kg/guard_dao2/S0.png').getbbox()
KV=round((gb[3]-gb[1])/(2*(s0.height-8)*out['hero3']['S0'][4]),4);open('/tmp/ksc','w').write(str(KV));print('KSC',KV,'倍数范围',min(v[4] for F in out.values() for v in F.values()),max(v[4] for F in out.values() for v in F.values()))
