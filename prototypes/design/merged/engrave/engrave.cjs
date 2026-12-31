// MusicXML in, one endless line of engraved full score out. npm i verovio@6.5.0, then: node engrave.cjs score.musicxml OUT_DIR
// Verovio (LGPL-3.0) runs here only; the app ships its drawing, not its code.
const fs=require('fs');(async()=>{
 const {default:create}=await import('verovio/wasm');const {VerovioToolkit}=await import('verovio/esm');const tk=new VerovioToolkit(await create()),out=process.argv[3]+'/'
 tk.setOptions({breaks:'none',header:'none',footer:'none',scale:100,pageMarginLeft:0,pageMarginRight:0,pageMarginTop:0,pageMarginBottom:0,adjustPageHeight:true,adjustPageWidth:true,svgViewBox:true,mnumInterval:0,xmlIdSeed:1,svgRemoveXlink:true})
 if(!tk.loadData(fs.readFileSync(process.argv[2],'utf8')))throw Error(tk.getLog())
 fs.writeFileSync(out+'full.svg',tk.renderToSVG(1));fs.writeFileSync(out+'full.mei',tk.getMEI());fs.writeFileSync(out+'time.json',JSON.stringify(tk.renderToTimemap({includeMeasures:true})))
})()
