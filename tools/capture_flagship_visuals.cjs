/* Final default-state visual evidence. No changes to the served product. */
const fs=require('node:fs'),path=require('node:path');
const {execSync}=require('node:child_process');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const out=path.resolve('audit-artifacts/flagship-review');
(async()=>{
 const browser=await chromium.launch({headless:true});
 const report={sourceSha:execSync('git rev-parse HEAD',{encoding:'utf8'}).trim(),captured:new Date().toISOString(),sizes:[]};
 for(const [name,width,height]of[['desktop',1440,900],['desktop-tall',1440,1000],['tablet',768,1024],['mobile',390,844],['mobile-small',360,800]]){
  const page=await browser.newPage({viewport:{width,height},isMobile:width<600,hasTouch:width<600});
  await page.goto('http://127.0.0.1:8011/?prototype=flagship',{waitUntil:'networkidle'});
  await page.evaluate(()=>document.fonts.ready);await page.waitForFunction(()=>document.querySelector('[data-flagship]')?.dataset.ready==='true');
  await page.locator('img').evaluateAll(es=>es.forEach(e=>e.loading='eager'));
  for(const chapter of await page.locator('[data-chapter]').all()){await chapter.evaluate(e=>e.scrollIntoView({behavior:'instant',block:'start'}));await page.waitForTimeout(100);}
  await page.evaluate(()=>Promise.allSettled([...document.images].map(i=>i.decode())));
  await page.evaluate(()=>scrollTo(0,0));await page.waitForTimeout(250);
  await page.screenshot({path:path.join(out,name+'-cover.png')});
  await page.screenshot({path:path.join(out,name+'-full.png'),fullPage:true});
  report.sizes.push(await page.evaluate(({name,width,height})=>({name,width,height,overflow:document.documentElement.scrollWidth>innerWidth,broken:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),caption:{left:document.querySelector('.fl-hero-portrait figcaption').getBoundingClientRect().left,padding:getComputedStyle(document.querySelector('.fl-hero-portrait figcaption')).paddingLeft},fonts:document.fonts.status}),{name,width,height}));
  for(const [label,selector]of[['marquee','.fl-marquee'],['atlas','#skin-atlas'],['exhibition','#treatment-exhibition'],['doctor','#the-doctor'],['care','#care-experience'],['scope','#practice-scope'],['journal','#skin-notes'],['clinics','#our-clinics'],['faq','#before-your-visit'],['consultation','.fl-close']]){
   await page.locator(selector).evaluate(e=>e.scrollIntoView({block:'start',behavior:'instant'}));await page.waitForTimeout(250);await page.screenshot({path:path.join(out,name+'-'+label+'.png')});
  }
  if(name==='desktop'||name==='mobile')for(let i=1;i<=5;i++){await page.locator('#care-'+i).evaluate(e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-innerHeight*.35));await page.waitForTimeout(300);await page.screenshot({path:path.join(out,name+'-care-stage-'+i+'.png')});}
  await page.close();
 }
 await browser.close();fs.writeFileSync(path.join(out,'visual-captures.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
