"""战斗 HUD 素材离线切图：三张 4×3 绿底素材表 → sprites/ui2/*.webp（透明、去绿边、裁边）。
按连通块的重心归格，素材有偏移也不会切错；高亮框四个角归在同一格里。
用法: python3 tools/ui_cut.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
OUT='sprites/ui2';os.makedirs(OUT,exist_ok=True)
NAMES={'ui_frame':['avatar_frame','info_panel','exp_bar','map_frame','skill_slot','key_plate','title_frame','menu_btn','combo_bar','combo_hl','arrow_down','arrow_fold'],
 'ui_control':['taiji_frame','taiji_disk','hp_box','qi_box','joy_ring','joy_knob','mb_btn','mb_btn_on','portrait_old','map_dir','map_goal','dot_red'],
 'ui_icon':['ic_atk','ic_dash','ic_rush','ic_spin','ic_quake','ic_pot','ic_pot2','ic_tp','ic_book','ic_bag','ic_wuji','ic_set']}
def key(a):
    a=a.astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    ex=g-np.maximum(r,b)
    al=np.clip((90-ex)/50,0,1)
    sp=np.clip(ex,0,None)
    rgb=a[...,:3].copy();rgb[...,1]=np.where(ex>0,g-sp,g)
    return rgb,al
def cut(sheet,names,C=4,Rw=3):
    im=np.array(Image.open(f'art/src/UI/{sheet}.png').convert('RGB'))
    H,W=im.shape[:2];rgb,al=key(im)
    lab,n=ndimage.label(al>.5)
    sz=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
    cms=ndimage.center_of_mass(al>.5,lab,range(1,n+1))
    cell={}
    for k,(cy,cx) in enumerate(cms):
        if sz[k]<30:continue
        c=int(cy//(H/Rw))*C+int(cx//(W/C));cell.setdefault(c,[]).append(k+1)
    for c,name in enumerate(names):
        m=np.isin(lab,cell.get(c,[]))
        m=ndimage.binary_dilation(m,iterations=2)
        ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        a=(al*m)[y0:y1,x0:x1];o=np.dstack([rgb[y0:y1,x0:x1],a*255]).astype(np.uint8)
        Image.fromarray(o,'RGBA').save(f'{OUT}/{name}.webp','WEBP',lossless=True,method=6)
        print(sheet,c+1,name,o.shape[1],o.shape[0])
for s,n in NAMES.items():cut(s,n)
cut('ui_icon2',['ic_jianqi','ic_tiaoxi','ic_jingang','ic_tafeng','ic_zhenhe','ic_interact'],3,2)
cut('ui_state',['st_lock','st_empty','st_cd','st_noqi','st_ready','st_alert'],3,2)
# 新主角头像（单张）
im=np.array(Image.open('art/src/UI/主角头像.webp').convert('RGB'));rgb,al=key(im)
Image.fromarray(np.dstack([rgb,al*255]).astype(np.uint8),'RGBA').save(f'{OUT}/portrait.webp','WEBP',lossless=True,method=6)
# 太极内盘拆两色遮罩：红半（生命）、蓝半（真气），各自带原图颜色；另存一张压暗的空盘
d=np.array(Image.open(f'{OUT}/taiji_disk.webp')).astype(int)
r,g,b,a=d[...,0],d[...,1],d[...,2],d[...,3]
red=(r>b+20)&(a>0);blue=(b>r+10)&(a>0)
lab,n=ndimage.label(red);
big=lambda L,k:np.isin(L,[i+1 for i,s in enumerate(ndimage.sum(np.ones_like(L),L,range(1,k+1))) if s>500])
red=ndimage.binary_closing(big(lab,n),iterations=2);lab,n=ndimage.label(blue);blue=ndimage.binary_closing(big(lab,n),iterations=2)
blue&=~red
rest=(a>0)&~red&~blue
def save(mask,name):
    o=d.copy();o[...,3]=np.where(mask,a,0);Image.fromarray(o.astype(np.uint8),'RGBA').save(f'{OUT}/{name}.webp','WEBP',lossless=True,method=6)
save(red|rest&(np.arange(d.shape[1])[None,:]<d.shape[1]//2),'taiji_red');save(blue|rest&(np.arange(d.shape[1])[None,:]>=d.shape[1]//2),'taiji_blue')
e=d.copy();e[...,:3]=(e[...,:3]*.22+np.array([10,6,14])).astype(int);Image.fromarray(e.astype(np.uint8),'RGBA').save(f'{OUT}/taiji_empty.webp','WEBP',lossless=True,method=6)
# ---- 第二批通用组件：按连通块重心在 x、y 上的最大间隙分行列（不机械等分）----
def cut_gap(sheet,names,C,Rw):
    im=np.array(Image.open(f'art/src/UI/{sheet}.png').convert('RGB'));rgb,al=key(im)
    lab,n=ndimage.label(al>.5);sz=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
    cms=[c for k,c in enumerate(ndimage.center_of_mass(al>.5,lab,range(1,n+1)))];ks=[k+1 for k in range(n) if sz[k]>=30]
    def bands(vals,cnt):
        v=sorted(vals);gaps=sorted(range(len(v)-1),key=lambda i:v[i+1]-v[i])[-(cnt-1):];cuts=sorted((v[i]+v[i+1])/2 for i in gaps)
        return lambda x:sum(x>c for c in cuts)
    big=[k for k in ks if sz[k-1]>2000]
    ry=bands([cms[k-1][0] for k in big],Rw);rx=bands([cms[k-1][1] for k in big],C)
    cell={}
    for k in ks:cy,cx=cms[k-1];cell.setdefault(ry(cy)*C+rx(cx),[]).append(k)
    for c,name in enumerate(names):
        m=ndimage.binary_dilation(np.isin(lab,cell.get(c,[])),iterations=2);ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        o=np.dstack([rgb[y0:y1,x0:x1],(al*m)[y0:y1,x0:x1]*255]).astype(np.uint8)
        Image.fromarray(o,'RGBA').save(f'{OUT}/{name}.webp','WEBP',lossless=True,method=6);print(sheet,c+1,name,o.shape[1],o.shape[0])
cut_gap('ui_widget',['btn_n','btn_h','btn_p','btn_d','tab_n','tab_s','tab_h','tab_d','bt_close','bt_prev','bt_next','bt_ok'],4,3)
cut_gap('ui_panel',['pn_win','pn_inset','pn_tip','pn_title','pn_info','pn_div'],3,2)
# ---- 第三批：装备格 / 装备图标 ----
cut('ui_equipslot',['eq_empty','eq_sel','ph_wq','ph_tou','ph_jia','ph_xie','ph_yao','ph_shi','qf_0','qf_1','qf_2','qf_3'])
cut('ui_items_gear',['it_hanjian','it_jiudao','it_tiejian','it_huanshou','it_bumao','it_tiekui','it_buyi','it_zhajia','it_buxie','it_pixue','it_pikui','it_caoxie'])
cut('ui_items_acc',['it_toujin','it_pijia','it_yao1','it_yao2','it_shi1','it_shi2','it_shi3','it_shi4','it_shi5','it_yao3','it_shi6','it_shi7'])
