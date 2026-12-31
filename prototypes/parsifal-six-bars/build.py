import json
s={x['id']:x for x in json.load(open('data/seats.json'))['seats']}
def pack(i,name,note):
    a=s[i]['aur'];p=dict(a['pit']);p['r']=[t[:6]+[[],t[7]] for t in p['r']]
    return dict(name=name,note=note,aur=dict(version=2,rt=a['rt'],singer=dict(t0=a['singer']['t0']),pit=p))
S=[pack('orchestra:M:101','Orchestra, row M','45 feet from the pit. Close and clear.'),
pack('dress_circle:L:101','Dress Circle, row L','125 feet away, tucked under the balcony. The room goes quiet on you.'),
pack('balcony:A:101','Balcony, row A','128 feet away with open air above. Nearly the same distance, about 3 decibels louder.')]
h=open('prototypes/parsifal-six-bars/template.html').read().replace('/*ROOM*/',open('web/room-audio.js').read()).replace('/*SEATS*/',json.dumps(S))
open('prototypes/parsifal-six-bars/index.html','w').write(h);print(len(h))
