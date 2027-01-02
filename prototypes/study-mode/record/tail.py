import sys,glob,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
n=sys.argv[1]
def one(f):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-sseof','-4','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'f4')
    d=lambda x: round(20*np.log10(np.sqrt((x**2).mean())+1e-9)) if len(x) else None
    L=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    return f.split('/')[-2][0]+f.split('/')[-1][:-5],round(L,2),d(a[-16000:-8000]),d(a[-8000:-4000]),d(a[-4000:-1600]),d(a[-400:])
with T(4) as t:
    for r in t.map(one,sorted(glob.glob(f'/tmp/a/rec/{n}/lines/*')+glob.glob(f'/tmp/a/rec/{n}/strings/*'))):
        if r[-1] is not None and r[-1]>-60: print(r)
