// The private website. Page and recordings both come from the private R2 bucket; nobody gets anything without Cloudflare Access.
// The page lives under site/VERSION/ (SITE says which one is shown), recordings under WORK/SCENE/VERSION/.
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css; charset=utf-8',json:'application/json',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',webp:'image/webp',woff2:'font/woff2',mp3:'audio/mpeg',flac:'audio/flac',m4a:'audio/mp4',txt:'text/plain; charset=utf-8'}
const no=(s,t,h)=>new Response(t,{status:s,headers:{'cache-control':'no-store',...h}})
export default{async fetch(req,env,ctx){
 const who=ctx.access&&(await ctx.access.getIdentity().catch(()=>null))?.email?.toLowerCase()
 if(!who||!env.ALLOWED||!env.ALLOWED.toLowerCase().split(/[\s,]+/).includes(who))return no(403,'Not open to you.')
 if(req.method!=='GET'&&req.method!=='HEAD')return no(405,'Only reading here.',{allow:'GET, HEAD'})
 let path;try{path=decodeURIComponent(new URL(req.url).pathname)}catch{return no(400,'That address is not valid.')}
 const media=path.startsWith('/media/'),key=media?path.slice(7):`site/${env.SITE}${path.endsWith('/')?path+'index.html':path}`
 const head=o=>{const h=new Headers({'accept-ranges':'bytes','x-content-type-options':'nosniff','content-type':TYPES[key.split('.').pop()]||'application/octet-stream',etag:o.httpEtag,
  'cache-control':media?'private, max-age=31536000, immutable':'private, no-cache'});return h} // a changed recording has a new folder; the page is asked for again each time
 if(req.method==='HEAD'){const o=await env.MEDIA.head(key);if(!o)return new Response(null,{status:404});const h=head(o);h.set('content-length',o.size);return new Response(null,{headers:h})}
 let o;try{o=await env.MEDIA.get(key,{range:req.headers,onlyIf:req.headers})}catch{return no(416,'That part does not exist.')}
 if(!o)return no(404,'Nothing here.')
 const h=head(o);if(!o.body)return new Response(null,{status:304,headers:h})
 if(req.headers.has('range')&&o.range){const a=o.range.offset??o.size-o.range.suffix,n=o.range.length??o.size-a;h.set('content-range',`bytes ${a}-${a+n-1}/${o.size}`);h.set('content-length',n);return new Response(o.body,{status:206,headers:h})}
 return new Response(o.body,{headers:h})
}}
