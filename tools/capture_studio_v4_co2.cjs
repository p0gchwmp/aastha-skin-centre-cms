const {chromium}=require('playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const out=process.argv[2]||'audit-artifacts/fractional-co2-artwork-pilot-2026-11-17';
const report={sourceSha:process.env.STUDIO_SOURCE_SHA||'working',layouts:[],errors:[]};
(async()=>{
 await fs.mkdir(out,{recursive:true});const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 try{for(const[mode,port]of[['before',8991],['H1',8992]]){
  await fs.mkdir(path.join(out,mode),{recursive:true});
  for(const width of[1440,768,390,320]){
   const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'}),p=await context.newPage();
   p.on('pageerror',e=>report.errors.push(String(e)));p.on('response',r=>{if(r.status()>=400)report.errors.push(`${r.status()} ${r.url()}`)});
   await p.goto(`http://127.0.0.1:${port}/treatments/fractional-co2-laser/`);
   await p.evaluate(async()=>{await document.fonts.ready;document.querySelectorAll('img').forEach(i=>i.loading='eager');await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))});
   assert.equal(await p.locator('[data-page-artwork=co2]').count(),mode==='H1'?1:0);
   const geometry=await p.evaluate(()=>{
    const image=document.querySelector('.v10-art-window img'),read=document.querySelector('.v4-read-start'),prose=document.querySelector('article.st-prose');
    return{width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,title:document.querySelector('h1').textContent,
     image:image?{src:image.currentSrc,naturalWidth:image.naturalWidth,rect:image.getBoundingClientRect().toJSON(),fit:getComputedStyle(image).objectFit}:null,
     readBottom:read.getBoundingClientRect().bottom,proseLength:prose.textContent.length};
   });
   assert.equal(geometry.overflow,0);assert(geometry.proseLength>500);
   if(mode==='H1'){assert.equal(geometry.image.fit,'contain');if(width<=1100)assert(geometry.readBottom<=geometry.image.rect.top);}
   await p.screenshot({path:path.join(out,mode,`co2-${width}.png`)});
   await p.locator('.v4-reading-cover').screenshot({path:path.join(out,mode,`opening-${width}.png`)});
   report.layouts.push({mode,...geometry});await context.close();
  }
 }assert.equal(report.errors.length,0);
 }finally{await browser.close();await fs.writeFile(path.join(out,'layouts.json'),JSON.stringify(report,null,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
