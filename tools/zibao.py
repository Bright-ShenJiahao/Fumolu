# 瘦自爆僵尸：大图(16帧，第8-10帧画错、最后一列被裁) + 补帧(蓄力/蓄力/腾空) 拼成标准 16 帧表，再 slice16
import sys;sys.path.insert(0,'tools')
from slice import magenta_fg,runs,slice16
from PIL import Image
import numpy as np,json,re
from scipy import ndimage
def load(f):
    a=np.array(Image.open(f).convert('RGB'));k=magenta_fg(a.astype(int));return a,k
def cells(a,k,rowband,it=6,minpx=1500):
    y0,y1=rowband;band=k[y0:y1+1];col=ndimage.binary_dilation(band.any(0),iterations=it)
    out=[]
    for c0,c1 in runs(col,10):
        sub=band[:,c0:c1+1]
        if sub.sum()<minpx:continue
        ys,xs=np.where(sub);out.append((c0+xs.min(),y0+ys.min(),c0+xs.max(),y0+ys.max()))
    return out
def yw(a,k,b):
    x0,y0,x1,y1=b;s=a[y0:y1+1,x0:x1+1].astype(int);m=k[y0:y1+1,x0:x1+1]&(s[:,:,0]>170)&(s[:,:,1]>120)&(s[:,:,2]<110)
    xs=np.where(m.any(0))[0];return xs.max()-xs.min()+1
A,K=load('art/src/monsters/瘦爆尸.webp');P,PK=load('art/src/monsters/瘦爆尸_补帧.webp')
RB=[r for r in runs(K[:1000].any(1),20)][:5];RP=runs(PK.any(1),20)
print('rows',RB,RP)
CW,CH=320,330;out=Image.new('RGB',(CW*16,CH*5),(255,0,255))
for r in range(5):
    C=cells(A,K,RB[r]);print(r,'big',len(C))
    Q=cells(P,PK,RP[r]);print(r,'patch',len(Q))
    sc=(C[0][3]-C[0][1]+1)/((Q[0][3]-Q[0][1]+1)/0.88)
    seq=[('A',C[i]) for i in range(8)]+[('P',Q[i]) for i in range(3)]+[('A',C[i]) for i in range(11,15)]+[('A',C[14])]
    gP=max(q[3] for q in Q[:2])
    for c,(src,b) in enumerate(seq):
        a,k=(A,K) if src=='A' else (P,PK);x0,y0,x1,y1=b
        im=Image.fromarray(np.where(k[y0:y1+1,x0:x1+1,None],a[y0:y1+1,x0:x1+1],np.array([255,0,255],np.uint8)).astype(np.uint8))
        lift=0
        if src=='P':
            im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS);lift=int((gP-y1)*sc)
        out.paste(im,(c*CW+(CW-im.width)//2,(r+1)*CH-12-im.height-lift))
out.save('/tmp/zb_sheet.png')
import slice as SL
SL._cols=lambda band,minw=40,split=True:[(c*CW,c*CW+CW-1) for c in range(16)]
key,meta=SL.slice16('/tmp/zb_sheet.png','gh_zibao',40,split_x=CW*16,cuts=[i*CH for i in range(6)])
s=open('sprites/gh_full.js').read();d=json.loads(re.search(r',(\{.*\})\);',s).group(1));d['kg/gh_zibao']=meta
open('sprites/gh_full.js','w').write('Object.assign(window.FULL=window.FULL||{},'+json.dumps(d)+');')
# 图鉴头像
ys,xs=np.where(K[1000:,:800]);Image.fromarray(A[1000+ys.min():1000+ys.max()+1,xs.min():xs.max()+1]).save('sprites/kg/gh_zibao/face.png')
print('ok')
