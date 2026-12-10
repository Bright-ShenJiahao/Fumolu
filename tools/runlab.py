# 跑步帧调试页：python3 tools/runlab.py → dist/跑步调试.html（图内嵌）
import os,base64,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=['E','SE','S','NE','N']
def b64(p):return 'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
img={};meta={}
for key,ids in (('herorun',range(6)),('herohd',[0,1,2,3,4,5,6,7])):
    F=json.loads(open(f'{R}/sprites/{key}_full.js').read().split(',',1)[1].rsplit(')',1)[0])['kg/'+key]['f']
    for d in D:
        for i in ids:img[f'{key}/{d}{i}']=b64(f'{R}/sprites/kg/{key}/{d}{i}.png');meta[f'{key}/{d}{i}']=F[f'{d}{i}']
html=open(f'{R}/tools/runlab_tpl.html',encoding='utf8').read().replace('/*DATA*/','const IMGS='+json.dumps(img)+',META='+json.dumps(meta)+';')
os.makedirs(f'{R}/dist',exist_ok=True);open(f'{R}/dist/跑步调试.html','w',encoding='utf8').write(html);print(len(html)//1024,'KB')
