# 原版主角「不重画」修复 demo：① 对比/饱和度曲线 ② 腰带暗红→识别红 ③ 左上内侧 1px 轮廓光（背影尤其需要）
import sys,numpy as np
from PIL import Image
RED={(44,16,21):(110,22,30),(58,21,28):(158,34,40)}
def fix(im,red=True,rim=True,ct=True):
    a=np.array(im.convert('RGBA')).astype(np.float32);rgb=a[...,:3];al=a[...,3]>0
    if red:   # 腰部一带（身高 45%-68%）偏红的暗色像素 → 识别红
        ys=np.where(al.any(1))[0];y0,y1=ys.min(),ys.max();H=y1-y0
        band=np.zeros_like(al);band[int(y0+H*.50):int(y0+H*.62)]=True
        r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
        m=band&al&(r>g*2.2)&(r>b*1.6)&(r<130)
        k=np.clip((r[m]-25)/50,0,1)[:,None]
        rgb[m]=np.array([105,20,26])*(1-k)+np.array([200,42,44])*k
    if ct:
        l=rgb.mean(-1,keepdims=True)
        rgb[:]=l+(rgb-l)*1.18                       # 饱和度
        rgb[:]=128+(rgb-110)*1.15                   # 对比，中点偏暗
    if rim:
        sh=np.zeros_like(al);sh[1:,1:]=al[:-1,:-1]   # 左上方向没像素 = 受光边
        edge=al&~sh;inner=np.zeros_like(al);inner[1:,1:]=al[1:,1:]&al[:-1,:-1]  # 只取实体内侧
        e=edge
        rgb[e]=rgb[e]*.35+np.array([240,212,170])*.65
    a[...,:3]=np.clip(rgb,0,255);return Image.fromarray(a.astype(np.uint8))
