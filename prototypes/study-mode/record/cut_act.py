"""Cuts an act recorded in one go (strings_act.py) into scenes, on the Mac.  python3 cut_act.py act.json EXPORT_DIR OUT_DIR
The files are named 01... to 30... by track; studio = one-note-at-a-time track plus chord track."""
import sys,os,json,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
j=json.load(open(sys.argv[1])); src,out=sys.argv[2:4]; f=lambda i:glob.glob(f'{src}/{i:02d}[!0-9]*.aif')[0]; tr={(t['kind'],t['part'],t['div']):t for t in j['tracks']}; jobs=[]
for s in j['scenes']:
    d=f"{out}/{s['scene']}"; os.makedirs(d,exist_ok=True); cut=['-ss',str(s['start']),'-t',str(s['length']+5.5)]
    for k,p,v in tr:
        if k=='poly' or not(tr[k,p,v]['notes'] or k=='mono' and tr['poly',p,v]['notes']): continue
        o=f"{d}/{p}{v}-{'studio' if k=='mono' else k}.flac"; n=['-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24',o]
        if k=='section' or not tr['poly',p,v]['notes']: jobs.append([*cut,'-i',f(tr[k,p,v]['track']),*n])
        else: jobs.append([*cut,'-i',f(tr[k,p,v]['track']),*cut,'-i',f(tr['poly',p,v]['track']),'-filter_complex','[0][1]amix=inputs=2:normalize=0',*n])
def run(a):
    r=subprocess.run(['ffmpeg','-v','error','-y',*a],capture_output=True,text=True); return r.returncode,r.stderr[:200],a[-1]
with ThreadPoolExecutor(4) as p:
    bad=[x for x in p.map(run,jobs) if x[0] or x[1]]
print(len(jobs),'files',bad)
