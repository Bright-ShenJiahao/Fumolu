# 小怪动作帧提示图：灰色剪影（姿势+武器位置），每种怪两张：待机走路 8 列 / 攻击受击死亡 8 列；外加设计稿裁出的角色参考图
import sys,json,re,glob,numpy as np;sys.path.insert(0,'tools')
from slice import magenta_fg
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],30)
C=512;FOOT=470;DN={'E':'朝右(正侧面)','SE':'朝右下','S':'正面','NE':'朝右上(背)','N':'背面'};DIRS=['E','SE','S','NE','N']
def meta(k):
    f=[x for x in glob.glob('sprites/*_full.js') if f'"kg/{k}"' in open(x).read()][0]
    return json.loads(re.search(r',(\{.*\})\);?\s*$',open(f).read(),re.S).group(1))[f'kg/{k}']['f']
def sil(im):
    a=np.array(im.convert('RGBA')).astype(int);m=a[...,3]>0
    body=ndimage.binary_fill_holes(ndimage.binary_closing(m,np.ones((3,3))))
    o=np.zeros_like(a,dtype=np.uint8);o[body]=(95,95,105,255);return Image.fromarray(o)
def sheet(out,key,frames,H=400):
    M=meta(key);hs=[Image.open(f'sprites/kg/{key}/S0.png').getbbox()];h0=hs[0][3]-hs[0][1];s=H/h0
    o=Image.new('RGB',(len(frames)*C,5*C),(255,0,255));d=ImageDraw.Draw(o)
    for ri,dn in enumerate(DIRS):
        for ci,(f,lab) in enumerate(frames):
            im=sil(Image.open(f'sprites/kg/{key}/{dn}{f}.png'));w,h,ax,dy=M[f'{dn}{f}'][:4]
            im2=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
            x=ci*C+256-round(ax*3*s);y=ri*C+FOOT-im2.height+round(dy*3*s)
            x=max(ci*C+20,min(x,ci*C+C-20-im2.width));o.paste(im2,(x,max(ri*C+40,y)),im2)
            d.rectangle((ci*C,ri*C,ci*C+C-1,ri*C+C-1),outline=(0,0,0),width=3);d.line((ci*C+20,ri*C+FOOT,ci*C+C-20,ri*C+FOOT),fill=(0,160,255),width=3)
            d.text((ci*C+10,ri*C+6),f'{DN[dn]} · {lab}',font=F,fill=(0,0,0))
    o.save(out);print(out,o.size)
def crop(p,box,out):
    a=np.array(Image.open(p).convert('RGB')).astype(int);W,H=a.shape[1],a.shape[0]
    x0,y0,x1,y1=[int(v) for v in (box[0]*W,box[1]*H,box[2]*W,box[3]*H)];sub=a[y0:y1,x0:x1];k=magenta_fg(sub);k[:,:4]=0;k[:,-4:]=0;k[:4]=0;k[-4:]=0
    lab,n=ndimage.label(ndimage.binary_dilation(k,iterations=3));sz=ndimage.sum(k,lab,range(1,n+1));m=lab==(np.argmax(sz)+1)
    ys,xs=np.where(m);Y0,Y1,X0,X1=ys.min()-20,ys.max()+20,xs.min()-20,xs.max()+20
    Image.fromarray(sub[max(0,Y0):Y1,max(0,X0):X1].astype(np.uint8)).save(out)
B='art/src/怪物设计/四兵设计.webp';A='art/src/怪物设计/自爆僵尸设计.webp';O='art/src/怪物设计/'
MON=[('农兵','yb_nong2',(.206,.55,.395,.985),B),('弓手','yb_gong2',(.406,.55,.595,.985),B),('刀盾手','yb_dun2',(.606,.55,.795,.985),B),('狂徒','gh_kuang2',(.806,.55,.995,.985),B),('自爆僵尸','gh_zibao2',(.61,.2,.79,.98),A)]
for n,k,box,src in MON:
    crop(src,box,O+f'定稿_{n}.png')
    sheet(O+f'剪影_{n}_1待机走路.png',k,[(0,'待机1'),(1,'待机2')]+[(i,f'走{i-1}') for i in range(2,8)])
    if n=='自爆僵尸':sheet(O+f'剪影_{n}_2蓄力跳扑死亡.png',k,[(8,'蓄力1'),(9,'蓄力2'),(10,'跳扑'),(11,'受击'),(12,'死1'),(13,'死2'),(14,'死3'),(15,'死4')])
    else:sheet(O+f'剪影_{n}_2攻击死亡.png',k,[(8,'攻击1'),(9,'攻击2'),(10,'攻击3'),(11,'受击'),(12,'死1'),(13,'死2'),(14,'死3'),(15,'死4')])
