import mido,json,sys
mid,bt,out=sys.argv[1:4];m=mido.MidiFile(mid);T=m.ticks_per_beat;ev={}
for tr in m.tracks:
    t=0
    for x in tr:
        t+=x.time
        if x.type=='set_tempo':ev[t]=x.tempo
end=max(sum(x.time for x in tr) for tr in m.tracks);k=sorted(ev);P=[(0,0.)];s=0
for i,a in enumerate(k):
    z=k[i+1] if i+1<len(k) else end
    if z>a:s+=(z-a)/T*ev[a]/1e6;P.append((z/T,s))
# fewest straight lines that stay within 6 ms
O=[P[0]];i=0
while i<len(P)-1:
    j=i+1
    for c in range(i+2,min(len(P),i+60)):
        q0,s0=P[i];q1,s1=P[c]
        if all(abs(s0+(s1-s0)*(q-q0)/(q1-q0)-s)<.006 for q,s in P[i+1:c]):j=c
    i=j;O.append(P[i])
O=[[round(a,3),round(b,3)] for a,b in O];print(len(P),'->',len(O),O[-1],json.load(open(bt))[-1]);json.dump(O,open(out,'w'))
