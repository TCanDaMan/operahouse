"""Logic ends its export at the last bar line; a line still sounding there is carried on to its written end and then dies away.  python3 mend.py NAME EXTRA_SECONDS DECAY_DB_PER_S FILE..."""
import sys,glob,subprocess,numpy as np,os
n,ex,dec=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); SR=48000
for pat in sys.argv[4:]:
    f=glob.glob(f'/tmp/a/rec/{n}/{pat}*.flac')[0]; 
    if os.path.exists(f'/tmp/a/rec/{n}/orig/'+f.split('/')[-1]): continue
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
    need=int((ex+60/dec)*SR); x=int(.12*SR); seg=y[-int(1.3*SR):-int(.15*SR)]; out=y[:-int(.02*SR)]; c=np.sin(np.linspace(0,np.pi/2,x))[:,None]
    N0=len(y)
    while len(out)<N0+need:
        a=out[-x:]*c[::-1]+seg[:x]*c; out=np.concatenate([out[:-x],a,seg[x:]])
    out=out[:N0+need]; t=np.arange(need)/SR; g=10**(-np.clip(t-ex,0,None)*dec/20); out[N0:]*=g[:,None]
    os.makedirs(f'/tmp/a/rec/{n}/orig',exist_ok=True); os.rename(f,f'/tmp/a/rec/{n}/orig/'+f.split('/')[-1])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24',f],input=out.astype('f4').tobytes(),check=True)
    b=lambda a,z:[round(20*np.log10(np.sqrt((out[int(k*SR):int((k+.2)*SR)]**2).mean())+1e-9)) for k in np.arange(a,z,.2)]
    print(f,N0/SR,len(out)/SR,b(N0/SR-1,len(out)/SR-.3))
