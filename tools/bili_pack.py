# 伏魔录 → B站「Toy」平台 zip 包。用法：python3 tools/bili_pack.py   → dist/fumolu_bili.zip
# 做的事：复制 index.html + sprites/（去掉调试台用的图集），在 index.html 最前面注入 B站 SDK 桥接，
# 调整右上角避让（齿轮挪到左上角色卡下面），打 zip 并检查大小和绝对路径。
import os, re, shutil, zipfile, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'dist'); STAGE = os.path.join(OUT, 'bili'); ZIP = os.path.join(OUT, 'fumolu_bili.zip')
SDK = '//s1.hdslb.com/bfs/seed/toy/app/sdk/toy-sdk.js'

BRIDGE = r"""<script>
/* ===== B站 Toy 桥接（打包时注入）===== */
window.BILI=true;
(function(){
  var KEYS=['dgZoom','fmOpt2','fml_bind'];           // 要同步到云端的本地设置
  var toyP=null;
  function toy(){ if(toyP) return toyP;
    toyP=new Promise(function(ok,no){
      if(window.toy) return ok(window.toy);
      if(location.protocol==='file:') return no(new Error('local'));   // 本地打开：不加载 SDK
      var s=document.createElement('script'); s.src='%SDK%';
      s.onload=function(){ window.toy?ok(window.toy):no(new Error('nosdk')); };
      s.onerror=function(){ no(new Error('nosdk')); };
      document.head.appendChild(s);
    }); toyP.catch(function(){}); return toyP; }
  window.BTOY=toy;
  // ---- 云存档：base64 后按 720 字节切段，sv_n 段数，sv_k0.. 各段 ----
  function b64e(str){ return btoa(unescape(encodeURIComponent(str))); }
  function b64d(b){ return decodeURIComponent(escape(atob(b))); }
  function pack(){ var o={}; KEYS.forEach(function(k){ var v=localStorage.getItem(k); if(v!=null) o[k]=v; }); return JSON.stringify(o); }
  function retry(fn,n){ return fn().catch(function(e){ var c=e&&(e.code||e.errCode||e.errno); if(n>0&&(c==307044||String(e).indexOf('307044')>=0)) return new Promise(function(r){setTimeout(r,4000);}).then(function(){return retry(fn,n-1);}); throw e; }); }
  var saveT=null,lastSaved='';
  window.BSAVE=function(){ clearTimeout(saveT); saveT=setTimeout(function(){
    var s=pack(); if(s===lastSaved) return;
    toy().then(function(t){ var b=b64e(s),o={sv_n:String(Math.ceil(b.length/720))};
      for(var i=0;i*720<b.length;i++) o['sv_k'+i]=b.slice(i*720,i*720+720);
      return retry(function(){ return Promise.resolve(t.setCloudStorage(o)); },2).then(function(){ lastSaved=s; });
    }).catch(function(){}); },3000); };
  var _set=Storage.prototype.setItem;
  Storage.prototype.setItem=function(k,v){ _set.call(this,k,v); if(this===window.localStorage&&KEYS.indexOf(k)>=0) window.BSAVE(); };
  function load(){ return toy().then(function(t){
      return retry(function(){ return Promise.resolve(t.getCloudStorage(['sv_n'])); },2).then(function(r){
        var n=+(r&&r.sv_n)||0; if(!n) return; var ks=[]; for(var i=0;i<n;i++) ks.push('sv_k'+i);
        return retry(function(){ return Promise.resolve(t.getCloudStorage(ks)); },2).then(function(r2){
          var b=''; for(var i=0;i<n;i++) b+=(r2&&r2['sv_k'+i])||'';
          var o=JSON.parse(b64d(b)); for(var k in o) if(KEYS.indexOf(k)>=0) _set.call(localStorage,k,o[k]);
          lastSaved=pack();
          try{ if(window.syncOpt) syncOpt(); if(window.bindUI){ try{BIND=Object.assign({},BIND0,JSON.parse(localStorage.getItem('fml_bind')||'{}'));}catch(e){} bindUI(); }
               var z=parseFloat(localStorage.getItem('dgZoom')); if(z&&window.setZoom) setZoom(z); }catch(e){}
        }); }); }).catch(function(){}); }
  // ---- 横屏全屏 + 安全区 ----
  function safe(a){ if(!a) return; var s=a.safeArea||a.safe||a; var L=+(s.left||0),R=+(s.right||0);
    document.documentElement.style.setProperty('--sl',L+'px'); document.documentElement.style.setProperty('--sr',R+'px');
    setTimeout(function(){ try{ window.dispatchEvent(new Event('resize')); }catch(e){} },50); }
  toy().then(function(t){
    try{ var r=t.setContainerMode&&t.setContainerMode({orientation:'landscape',fullscreen:true}); if(r&&r.catch) r.catch(function(){}); }catch(e){}
    try{ t.onContainerChange&&t.onContainerChange(safe); }catch(e){}
    load();
  }).catch(function(){});
  // ---- 玩家名：第一次点击屏幕时取 B站 昵称 ----
  var asked=false;
  function ask(){ if(asked) return; asked=true;
    toy().then(function(t){ return t.getUserProfile&&t.getUserProfile(); }).then(function(p){ if(p&&p.nickname) window.BILI_NAME=p.nickname; }).catch(function(){}); }
  ['pointerdown','touchstart','mousedown'].forEach(function(e){ document.addEventListener(e,ask,{passive:true,capture:true}); });
})();
</script>
<style>
/* B站：右上角 100x44 是分享/关闭胶囊，齿轮挪到左上角色卡下面；左右避开刘海 */
body{box-sizing:border-box;padding-left:var(--sl,0px);padding-right:var(--sr,0px)}
#gear{right:auto!important;left:calc(14px + var(--sl,0px))!important;top:90px!important}
#set{right:auto!important;left:calc(14px + var(--sl,0px))!important;top:140px!important;max-height:calc(100vh - 150px);overflow:auto}
</style>
""".replace('%SDK%', SDK)

def main():
    shutil.rmtree(STAGE, ignore_errors=True); os.makedirs(STAGE)
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
    html = html.replace('<head>', '<head>\n' + BRIDGE, 1) if '<head>' in html else BRIDGE + html
    # 小地图下移，避开胶囊（齿轮已挪走，小地图本来就在 y≥60，这里再保险下移）
    html = html.replace("X=W-w-14,Y=64;", "X=W-w-14-(window.BILI?0:0),Y=window.BILI?58:64;")
    open(os.path.join(STAGE, 'index.html'), 'w', encoding='utf8').write(html)
    shutil.copytree(os.path.join(ROOT, 'sprites'), os.path.join(STAGE, 'sprites'), ignore=shutil.ignore_patterns('atlas'))
    if os.path.isdir(os.path.join(ROOT,'fonts')):shutil.copytree(os.path.join(ROOT,'fonts'),os.path.join(STAGE,'fonts'))   # 霞鹜文楷子集
    # 检查：绝对路径 / 外部引用
    bad = [m for m in re.findall(r'(?:src|href)=["\'](/[^"\']*|https?://[^"\']*)', html) if 'hdslb.com/bfs/seed/toy' not in m]   # B站 SDK 本身除外
    if bad: print('警告：发现绝对路径或外链', bad)
    if os.path.exists(ZIP): os.remove(ZIP)
    n = 0
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(STAGE):
            for f in fs:
                p = os.path.join(d, f); z.write(p, os.path.relpath(p, STAGE)); n += 1
    mb = os.path.getsize(ZIP) / 1e6
    with zipfile.ZipFile(ZIP) as z: root_ok = 'index.html' in z.namelist()
    print(f'{ZIP}  {mb:.1f} MB  {n} 个文件  根目录 index.html: {root_ok}')
    if mb > 50 or not root_ok: sys.exit('不符合 B站 要求')

if __name__ == '__main__': main()
