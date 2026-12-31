// node reach.cjs ACT_DIR: writes ACT_DIR/reach.js, how far each line reaches in each bar of the act (merged/sky.js), and is run by build.py
const fs=require('fs'),path=require('path'),Sky=require('../../merged/sky.js'),dir=process.argv[2],id=path.basename(dir)
const A=new Function(fs.readFileSync(`${dir}/${id}.js`,'utf8')+`;return ${id.toUpperCase()}`)(),n=A.bars.length,sky={}
A.pieces.forEach((_,i)=>{const P=JSON.parse(fs.readFileSync(`${dir}/${id}-${i}.json`));for(const l in P.lines)Sky.add(sky[l]??=Sky.make(n),P.lines[l],A.x,A.glyphs,P.x)})
fs.writeFileSync(`${dir}/reach.js`,`${id.toUpperCase()}.reach=`+JSON.stringify(Object.fromEntries(Object.entries(sky).map(([k,o])=>[k,Sky.pack(o)]))));console.log(id,'reach',fs.statSync(`${dir}/reach.js`).size>>10,'KB')
