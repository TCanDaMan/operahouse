import json,subprocess,numpy as np,sys
sys.path.insert(0,'/home/claude/operahouse/prototypes/study-mode'); sys.argv=['x']; import fullmix as X
SR=X.SR
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
def run(a,b,c,out):
    j=json.load(open('/home/claude/operahouse/prototypes/study-mode/data/bar-times.json')); j=j if isinstance(j,list) else j.get('bars',list(j.values())[0]); t=lambda n:j[n-1]['start']
    p=rd(a)[int((t(104)-.0)*SR):int((t(111)+.4)*SR)].copy(); k=int(.3*SR); p[:k]*=np.linspace(0,1,k)[:,None]; r=int(.5*SR); p[-r:]*=np.linspace(1,0,r)[:,None]
    at7=int((t(111)-t(104))*SR); at8=at7+int(10.754*SR); q=rd(b)[:int((10.754+.4)*SR)].copy(); q[-r:]*=np.linspace(1,0,r)[:,None]; w=rd(c)
    y=np.zeros((at8+len(w),2),np.float32); y[:len(p)]+=p; y[at7:at7+len(q)]+=q; y[at8:]+=w; print(out,len(y)/SR,abs(y).max(),'111 at',at7/SR,'113 at',at8/SR); X.save(y,out)
run('/tmp/a/q/v10.flac','/tmp/a/q/p7.flac','/tmp/a/q/p8.flac','/tmp/a/q/bars-104-158.mp3')
