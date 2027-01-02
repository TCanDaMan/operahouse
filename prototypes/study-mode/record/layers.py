import sys,subprocess,collections,numpy as np
fam=sys.argv[1]; d=collections.defaultdict(list); O=[]
for sc in sys.argv[2:]:
    sys.argv=['v',sc,fam]; g={'__name__':'x'}; exec(open('/tmp/a/vel.py').read(),g); O+=[(sc,)+o for o in g['out']]
for o in O: d[o[1]].append(o[6])
print(fam,len(O)); print(' '.join(f'{v}:{np.median(d[v]):.0f}({len(d[v])})' for v in sorted(d)))
