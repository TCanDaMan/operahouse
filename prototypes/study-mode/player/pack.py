"""Makes dist/, the version to publish: one packed sample file per instrument.  python3 pack.py"""
import base64, json, os, shutil
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/dist'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D+'/samples')
m=json.load(open(H+'/samples/manifest.json'))
for k,v in m['instruments'].items():
    out=[]
    for i,s in enumerate(v['samples']): out.append(base64.b64encode(open(f"{H}/samples/{s['file']}",'rb').read()).decode()); s['file']=f'{k}.json#{i}'
    open(f'{D}/samples/{k}.json','w').write('[\n'+',\n'.join(json.dumps(x) for x in out)+'\n]')
json.dump(m,open(D+'/samples/manifest.json','w'))
shutil.copytree(H+'/vendor',D+'/vendor'); os.remove(D+'/vendor/LICENSE')
for f in('index.html','sound.js'): shutil.copy(H+'/'+f,D)
shutil.copy(H+'/../data/parsifal-prelude.json',D)
