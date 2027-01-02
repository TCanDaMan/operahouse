"""send.py BUNDLES SESSION.json ACCOUNT   Sends the bundles to Cloudflare and prints the finishing token.
SESSION.json is the answer to POST /accounts/ID/workers/scripts/NAME/assets-upload-session: {"jwt":…,"buckets":[[hash,…],…]}. Its token lasts one hour and can do nothing but this."""
import sys,json,base64,subprocess,tempfile,pathlib,concurrent.futures as cf
d=pathlib.Path(sys.argv[1]);s=json.load(open(sys.argv[2]));s=s.get('result',s);acct=sys.argv[3]
def go(bucket):
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t);args=[]
        for h in bucket:(t/h).write_bytes(base64.b64encode((d/(h+'.bin')).read_bytes()));args+=['-F',f'{h}=<{t/h};type=application/octet-stream']
        (t/'auth').write_text(f'header = "Authorization: Bearer {s["jwt"]}"\n')
        r=subprocess.run(['curl','-sS','--retry','4','-K',str(t/'auth'),*args,f'https://api.cloudflare.com/client/v4/accounts/{acct}/workers/assets/upload?base64=true'],capture_output=True,text=True)
        try:a=json.loads(r.stdout)
        except ValueError:sys.exit(f'not sent: {r.stderr[:300]} {r.stdout[:300]}')
        if not a.get('success'):sys.exit(f'refused: {a.get("errors")}')
        return (a.get('result') or {}).get('jwt')
with cf.ThreadPoolExecutor(3) as x:done=[j for j in x.map(go,s['buckets']) if j]
print(len(s['buckets']),'groups sent',file=sys.stderr);print(done[-1] if done else s['jwt'] if not s['buckets'] else sys.exit('no finishing token'))
