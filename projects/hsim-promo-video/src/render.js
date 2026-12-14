const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const mode=process.argv[2]||'stills';const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('file://'+path.resolve('index.html'));await p.evaluate(()=>window.ready);
 const grab=async(t,f)=>{const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.93)},t);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))};
 if(mode==='stills'){fs.mkdirSync('stills',{recursive:true});const ts=process.argv.slice(3).map(Number);for(const t of ts)await grab(t,`stills/s_${t.toFixed(2)}.jpg`)}
 else{fs.mkdirSync('frames',{recursive:true});const fps=30,dur=38.28,N=Math.floor(dur*fps);for(let i=0;i<N;i++)await grab(i/fps,`frames/f${String(i).padStart(5,'0')}.jpg`)}
 console.log('errors:',errs);await b.close();})();
