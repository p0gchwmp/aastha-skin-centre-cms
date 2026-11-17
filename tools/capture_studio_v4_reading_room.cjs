const {chromium}=require('playwright');
const fs=require('node:fs/promises'),path=require('node:path');
const origin=process.env.READING_ORIGIN||'http://127.0.0.1:9001';
const out=process.argv[2]||'audit-artifacts/reading-room-2026-11-17/before';
(async()=>{await fs.mkdir(out,{recursive:true});const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});try{
 for(const width of [1440,768,390,320]){
  const c=await b.newContext({viewport:{width,height:900},reducedMotion:'reduce'}),p=await c.newPage();await p.goto(origin+'/blog/post-acne-dark-marks/');await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:path.join(out,`opening-${width}.png`)});
  await p.locator('.v4-reading-cover').screenshot({path:path.join(out,`cover-${width}.png`)});
  await p.locator('article.st-prose h2').nth(2).scrollIntoViewIfNeeded();await p.screenshot({path:path.join(out,`reading-${width}.png`)});
  await p.locator('.v4-reading-close').scrollIntoViewIfNeeded();await p.screenshot({path:path.join(out,`related-${width}.png`)});
  await p.locator('[data-st-menu]>summary').scrollIntoViewIfNeeded();await p.locator('[data-st-menu]>summary').click();await p.evaluate(async()=>{await Promise.all([...document.querySelectorAll('.st-menu-visual img')].filter(i=>i.getBoundingClientRect().width>0).map(i=>i.decode()))});await p.screenshot({path:path.join(out,`menu-${width}.png`)});await c.close();
 }
 await fs.writeFile(path.join(out,'capture-run.json'),JSON.stringify({sourceSha:require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim(),origin,widths:[1440,768,390,320],scenes:['opening','cover','reading','related','menu']},null,2));
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
