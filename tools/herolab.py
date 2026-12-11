# 生成主角帧调试台（单文件，图片内嵌）→ dist/主角帧调试.html
import base64,json,re,os,glob
T=open('tools/herolab_tpl.html').read();IM={};ME={}
for k,js in [('herohd','herohd_full.js'),('heromv','heromv_full.js'),('herorun','herorun_full.js')]:
    ME[k]=json.loads(re.search(r',(\{.*\})\);',open('sprites/'+js).read()).group(1))['kg/'+k]['f']
    for f in glob.glob(f'sprites/kg/{k}/*.png'):
        n=os.path.basename(f)[:-4]
        if re.match(r'^(E|SE|S|NE|N)\d+$',n):IM[k+'/'+n]='data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
T=T.replace('/*IMGS*/{}',json.dumps(IM)).replace('/*META*/{}',json.dumps(ME))
os.makedirs('dist',exist_ok=True);open('dist/主角帧调试.html','w').write(T);print(len(IM),len(T)//1024,'KB')
