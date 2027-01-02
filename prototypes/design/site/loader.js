// Short-lived helper: unpacks the bundles that came with it (pack.py) into the private bucket, a few each minute, then is deleted. No address of its own.
export async function unpack(env,most=3){let n=0,left=0
 for(const name of JSON.parse(env.BUNDLES)){const mark='loaded/'+name
  if(await env.MEDIA.head(mark))continue
  if(n>=most){left++;continue}
  const r=await env.ASSETS.fetch('https://x/'+name);if(!r.ok)throw Error(name+' '+r.status)
  const b=await r.arrayBuffer(),k=new DataView(b).getUint32(0),list=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,k)));let at=4+k
  for(const[key,size]of list){if(!await env.MEDIA.head(key))await env.MEDIA.put(key,new Uint8Array(b,at,size));at+=size} // never over a file that is there: a late run once put an old page file back
  if(at!==b.byteLength)throw Error(name+' is cut short')
  await env.MEDIA.put(mark,String(list.length));n++}
 return left}
export default{fetch:()=>new Response(null,{status:404}),scheduled:async(e,env)=>{console.log('left',await unpack(env))}}
