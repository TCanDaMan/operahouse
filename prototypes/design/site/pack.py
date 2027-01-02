"""pack.py OUT PREFIX=FOLDER ...   Packs folders into bundles of at most 12 MB for loader.js, and writes manifest.json.
Example: pack.py bundles site/v1=dist parsifal=media/parsifal
A bundle: 4 bytes length, a JSON list of [key, size], then the files one after another."""
import sys,os,json,struct,hashlib,base64,pathlib
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);assert not any(out.iterdir()),'OUT must be empty'
files=[(pre+'/'+p.relative_to(d).as_posix(),p) for a in sys.argv[2:] for pre,d in [a.split('=',1)] for p in sorted(pathlib.Path(d).rglob('*')) if p.is_file()]
groups=[[]];n=0
for k,p in files:
    s=p.stat().st_size
    if groups[-1] and n+s>12e6:groups.append([]);n=0
    groups[-1].append((k,p));n+=s
man={}
for g in groups:
    idx=json.dumps([[k,p.stat().st_size] for k,p in g]).encode();b=struct.pack('>I',len(idx))+idx+b''.join(p.read_bytes() for _,p in g)
    h=hashlib.sha256(base64.b64encode(b)+b'bin').hexdigest()[:32];(out/(h+'.bin')).write_bytes(b);man['/'+h+'.bin']={'hash':h,'size':len(b)}
(out/'manifest.json').write_text(json.dumps(man,separators=(',',':')));print(len(files),'files',len(man),'bundles',sum(v['size'] for v in man.values())>>20,'MB')
