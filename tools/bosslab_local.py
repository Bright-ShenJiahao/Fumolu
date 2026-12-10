# 把 bosslab.html 和它用到的图、数据全部内嵌成一个文件：dist/张梁调试台.html，双击就能打开（不需要网络）
import re,base64,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s=open(f'{R}/bosslab.html',encoding='utf8').read()
s=re.sub(r'<script src="(sprites/[^"]+\.js)"></script>',lambda m:'<script>'+open(f'{R}/{m.group(1)}',encoding='utf8').read()+'</script>',s)
imgs={k:'data:image/png;base64,'+base64.b64encode(open(f'{R}/sprites/atlas/{k}.png','rb').read()).decode() for k in ('zl2','zl3','herohd')}
s=s.replace("A.src='sprites/atlas/'+key+'.png';","A.src=ATLAS_IMG[key];")
s=s.replace('<script>\nconst DIRS=','<script>const ATLAS_IMG='+__import__('json').dumps(imgs)+';</script>\n<script>\nconst DIRS=',1)
os.makedirs(f'{R}/dist',exist_ok=True);open(f'{R}/dist/张梁调试台.html','w',encoding='utf8').write(s);print(os.path.getsize(f'{R}/dist/张梁调试台.html')//1024,'KB')
