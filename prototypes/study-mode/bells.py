"""Grail bells with weight.  Logic's Tubular Bells have next to nothing below three times the written pitch, so they sound light and high
(Tyler, 2026-12-31: "a little too light ... they could be deeper").  Tyler compared them and picked 2 ("a bit more depth"). The choice is "version" at "bell" in
template/orchestra.json: 1 as recorded, 2 more body, 3 an octave deeper, 4 deepest and darkest."""
import subprocess, numpy as np, polish as Z
SR=48000
def low(y,fc): return Z.lowpass(y,fc,1)
def octave(y):
    """the recording an octave lower, same speed"""
    o=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','rubberband=pitch=.5:transients=crisp:window=long','-f','f32le','-'],input=y.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    o=np.frombuffer(o,np.float32).reshape(-1,2); r=np.zeros_like(y); n=min(len(r),len(o)); r[:n]=o[:n]; return r
def body(notes,n,hum):
    """the missing low tones: the written pitch, a little of its octaves, slightly out of tune with itself so that it beats like bronze"""
    out=np.zeros((n,2),np.float32)
    for a,_z,k,v,*_ in notes:
        i=int(a*SR); f=440*2**((k-69)/12); m=min(n-i,9*SR)
        if m<=0: continue
        t=np.arange(m)/SR; amp=(v/110)**1.6
        for r,g,d in((.5,hum,4.5),(1,1,3.2),(1.5,.25,2.2),(2,.6,2.0),(3,.35,1.2),(4.07,.2,.8)):
            for c in(0,1): e=1+.0009*(1 if c else -1); out[i:i+m,c]+=(amp*g*(1-np.exp(-t/.006))*np.exp(-t/d)*(np.sin(2*np.pi*f*r*e*t)+.5*np.sin(2*np.pi*f*r*(2-e)*1.0015*t))).astype(np.float32)
    return out
def deepen(y,notes,version):
    if version==1 or not notes: return y
    rms=lambda x:np.sqrt((x.astype(np.float64)**2).mean()); R=rms(y); u=lambda x:x*np.float32(R/rms(x)); n=len(y)
    if version==2: y=u(.6*low(y,2600)+.8*u(body(notes,n,.25)))
    if version==3: y=u(.35*low(y,2200)+.8*u(octave(y))+.7*u(body(notes,n,.25)))
    if version==4: y=u(.9*low(u(octave(y)),1300)+u(body(notes,n,.6)))
    return y.astype(np.float32)
