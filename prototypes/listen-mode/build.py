import json
t=json.load(open('times.json'));open('pub/index.html','w').write(open('template.html').read().replace('/*TIMES*/',json.dumps(t,separators=(',',':'))))
