import sys; sys.path.insert(0,'/tmp/a')
from callmix import *
O='/mnt/project-files/study-mode/listen/call/'; A='/tmp/a/call/'
ps=[('0 As it is now (trombones)',None),('1 Trombones, played again','02Trombones'),('2 One trombone','03Studio Trombone 1'),('3 Horn section','05French Horns'),('4 One horn','06French Horn Solo'),('5 Trumpets','07Trumpets')]
for nm,f in ps:
    y=old if f is None else make(A+f+'.flac',1600,0,0)[0]
    z=(bg+y)[:int(13*SR)].copy(); k=int(1.5*SR); z[-k:]*=np.linspace(1,0,k,dtype=np.float32)[:,None]; z*=10**(6/20)
    print(nm,'peak %.2f'%abs(z).max()); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-b:a','320k',f'{O}{nm}.mp3'],input=z.astype(np.float32).tobytes(),check=True)
b=ear(bg); t=ear(make(A+'02Trombones.flac',1600,0,0)[0])
print('bg/call',[ (s,round(rms(b[int(s*SR):int((s+1)*SR)])),round(rms(t[int(s*SR):int((s+1)*SR)]))) for s in range(0,18)])
