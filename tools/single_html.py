# 把游戏打成单个 HTML（所有图片内嵌成 data URI），输出 dist/伏魔录_单文件.html
import os,re,base64,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s=open(f'{R}/index.html',encoding='utf8').read()
s=re.sub(r'<script src="((?:sprites|data)/[^"]+\.js)"></script>',lambda m:'<script>'+open(f'{R}/{m.group(1)}',encoding='utf8').read()+'</script>',s)
D={}
AT=set(json.loads(open(f'{R}/sprites/atlas/all.js').read().split(',',1)[1].rsplit(')',1)[0]))
HDONLY=lambda p:('/kg/' in p and re.search(r'_(raw|big)/',p)) or ('/vilhd' in p or '/dghd' in p or '/heronew' in p or re.search(r'/trees/t\d+h\.png$',p) or ('/atlas/' not in p and False))   # 单文件是普通模式，不带高清图
for d,_,fs in os.walk(f'{R}/sprites'):
    if '/sprites/kg/' in d+'/' and (os.path.basename(d) in AT or re.search(r'_(raw|big)$',d)):continue   # 有图集的角色不再逐帧内嵌
    for f in fs:
        if HDONLY(os.path.join(d,f)):continue
        ext=f.rsplit('.',1)[-1]
        if ext in('png','webp','jpg'):p=os.path.relpath(os.path.join(d,f),R);D[p]=f'data:image/{"jpeg" if ext=="jpg" else ext};base64,'+base64.b64encode(open(os.path.join(d,f),'rb').read()).decode()
shim='<script>window.__HD=1;window.__IMGS='+json.dumps(D)+';(function(){const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get(){return d.get.call(this)},set(v){const k=String(v).replace(/^\\.\\//,"");if(window.__IMGS[k])v=window.__IMGS[k];else if(/^sprites\\//.test(k)){setTimeout(()=>this.onerror&&this.onerror(),0);return;}d.set.call(this,v)}});})();</script>'
s=s.replace('<head>','<head>'+shim,1)
if os.path.exists(f'{R}/fonts/wenkai.woff2'):s=s.replace('url(fonts/wenkai.woff2)','url(data:font/woff2;base64,'+base64.b64encode(open(f'{R}/fonts/wenkai.woff2','rb').read()).decode()+')')   # 字体内嵌
s=re.sub(r'(</title>)',r'\1<meta name="claude:search" content="伏魔录：三国题材的等距暗黑风动作游戏原型。玩家扮演戴斗笠的游侠，在黄巾地宫里用连招和技能对抗黄巾兵和鬼怪，最后挑战两阶段 Boss 张梁。像素画风，键盘鼠标或手机触屏操作。">',s,count=1)
os.makedirs(f'{R}/dist',exist_ok=True);o=f'{R}/dist/伏魔录_单文件.html';open(o,'w',encoding='utf8').write(s);print(len(D),'张图',os.path.getsize(o)//1024,'KB')
