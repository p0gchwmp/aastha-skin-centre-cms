/* Reproducible local captures and behavior checks; no external writes. */
const fs=require('node:fs'), path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const {AxeBuilder}=require(process.env.AXE_MODULE || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/@axe-core/playwright');
const out=path.resolve(process.env.V5_CAPTURE_DIR || 'audit-artifacts/v5-review');
const origin=process.env.V5_ORIGIN || 'http://127.0.0.1:8005';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true});
 const report={origin,results:[],routes:[],errors:[],screenshots:[]};
 for(const [name,width,height] of [['desktop-1440x900',1440,900],['desktop-1440x1000',1440,1000],['tablet-768x1024',768,1024],['mobile-390x844',390,844]]) {
  const context=await browser.newContext({viewport:{width,height}});
  const page=await context.newPage();
  page.on('pageerror',e=>report.errors.push({name,message:e.message}));
  await page.goto(origin+'/?prototype=v5',{waitUntil:'networkidle'});
  await page.evaluate(()=>document.fonts.ready);
  await page.screenshot({path:path.join(out,name+'-cover.png')});
  await page.screenshot({path:path.join(out,name+'-full.png'),fullPage:true});
  report.screenshots.push(name+'-cover.png',name+'-full.png');
  const layout=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,heading:document.querySelector('h1').getBoundingClientRect().toJSON(),action:document.querySelector('.v5-cover .v5-primary').getBoundingClientRect().toJSON(),portrait:document.querySelector('.v5-portrait img')?.getBoundingClientRect().toJSON(),words:[...document.querySelectorAll('[data-v5-concern]')].map(e=>({label:e.innerText,href:e.getAttribute('href')})),quickbars:[...document.querySelectorAll('nav[aria-label="Quick contact"]')].filter(e=>e.getBoundingClientRect().height>0).length}));
  const coverAxe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
  await page.locator('.v5-invitation').click();
  await page.waitForTimeout(300);
  await page.screenshot({path:path.join(out,name+'-concerns.png')});
  const choices=[];
  for(const key of ['acne','pigment','hair','medical','laser','aesthetic']) {
   const choice=page.locator(`[data-v5-concern="${key}"]`);
   if(!await choice.count()) {choices.push({key,missing:true});continue;}
   await choice.click();await page.waitForTimeout(280);
   const links=await page.locator(`[data-v5-path="${key}"] li a`).evaluateAll(es=>es.map(e=>({text:e.innerText,href:e.getAttribute('href')})));
   choices.push({key,links,backFocused:await page.locator('[data-v5-back]').evaluate(e=>e===document.activeElement)});
   if(key==='hair') await page.screenshot({path:path.join(out,name+'-hair-selection.png')});
   for(const link of links) if(!report.routes.some(item=>item.href===link.href)) {const response=await page.request.get(origin+link.href); report.routes.push({href:link.href,status:response.status()});}
   await page.locator('[data-v5-back]').click();
  }
  // Keyboard activation has no delayed motion and restores focus to the source.
  await page.locator('[data-v5-concern="acne"]').focus();await page.keyboard.press('Enter');
  const keyboard=await page.locator('[data-v5-path="acne"]').isVisible();
  const selectedAxe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
  await page.locator('[data-v5-back]').click();
  const focusRestored=await page.locator('[data-v5-concern="acne"]').evaluate(e=>e===document.activeElement);
  let menu=null;
  if(width<=900) {await page.evaluate(()=>scrollTo(0,0));await page.locator('.v5-mobile-menu summary').click();menu=await page.locator('.v5-mobile-menu nav').isVisible();await page.screenshot({path:path.join(out,name+'-menu.png')});}
  report.results.push({name,layout,choices,keyboard,focusRestored,menu,axe:{cover:coverAxe.violations,selected:selectedAxe.violations},incomplete:coverAxe.incomplete.map(v=>v.id)});
  await context.close();
 }
 const reduced=await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'});const rp=await reduced.newPage();
 await rp.goto(origin+'/?prototype=v5',{waitUntil:'networkidle'});await rp.locator('.v5-invitation').click();
 await rp.screenshot({path:path.join(out,'reduced-motion.png')});
 report.reduced=await rp.evaluate(()=>({choreography:document.querySelector('[data-v5-discovery]').hasAttribute('data-v5-choreography'),moving:document.getAnimations().filter(a=>a.playState==='running').length}));
 await reduced.close();
 report.dark=[];
 for(const [name,width,height] of [['dark-desktop',1440,900],['dark-mobile',390,844]]) {
  const dc=await browser.newContext({viewport:{width,height},colorScheme:'dark',reducedMotion:'reduce'});const dp=await dc.newPage();
  await dp.goto(origin+'/?prototype=v5',{waitUntil:'networkidle'});await dp.screenshot({path:path.join(out,name+'.png')});
  const audit=await new AxeBuilder({page:dp}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
  report.dark.push({name,violations:audit.violations});await dc.close();
 }
 const motion=await browser.newContext({viewport:{width:1440,height:1000}});const mp=await motion.newPage();
 await mp.goto(origin+'/?prototype=v5',{waitUntil:'networkidle'});
 const stageTop=await mp.locator('[data-v5-discovery]').evaluate(e=>e.offsetTop);
 for(const [label,offset] of [['line',0],['mid',170],['field',480]]) {await mp.evaluate(y=>scrollTo(0,y),stageTop+offset);await mp.waitForTimeout(100);await mp.screenshot({path:path.join(out,'transition-'+label+'.png')});}
 await mp.evaluate(y=>scrollTo(0,y),stageTop+80);await mp.waitForTimeout(100);
 const movingWord=mp.locator('[data-v5-concern="acne"]');const bounds=await movingWord.boundingBox();
 await mp.mouse.move(bounds.x+30,bounds.y+bounds.height/2);await mp.mouse.down();
 const downBounds=await movingWord.boundingBox();await mp.mouse.up();
 report.pointerDuringTransition={deltaX:downBounds.x-bounds.x,deltaY:downBounds.y-bounds.y,selected:await mp.locator('[data-v5-path="acne"]').isVisible()};
 await motion.close();
 const nojs=await browser.newContext({viewport:{width:390,height:844},javaScriptEnabled:false});const np=await nojs.newPage();
 await np.goto(origin+'/?prototype=v5',{waitUntil:'domcontentloaded'});await np.screenshot({path:path.join(out,'no-javascript-mobile.png'),fullPage:true});report.nojs={links:await np.locator('.v5-care-word').count(),primary:await np.locator('.v5-cover .v5-primary').isVisible()};await nojs.close();
 const video=await browser.newContext({viewport:{width:1440,height:900},recordVideo:{dir:path.join(out,'recordings'),size:{width:1440,height:900}}});const vp=await video.newPage();
 await vp.goto(origin+'/?prototype=v5',{waitUntil:'networkidle'});await vp.waitForTimeout(500);
 for(let i=0;i<13;i++){await vp.mouse.wheel(0,90);await vp.waitForTimeout(110);}
 await vp.locator('[data-v5-concern="hair"]').click();await vp.waitForTimeout(700);await vp.locator('[data-v5-back]').click();await vp.waitForTimeout(300);await vp.locator('[data-v5-concern="acne"]').click();await vp.waitForTimeout(600);
 const videoObject=vp.video();await video.close();fs.copyFileSync(await videoObject.path(),path.join(out,'v5-interaction.webm'));
 fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(report,null,2));
 await browser.close();
 console.log(JSON.stringify({scenarios:report.results.length,blockingAxe:report.results.reduce((s,r)=>s+r.axe.cover.length+r.axe.selected.length,0),errors:report.errors,routes:report.routes.length,brokenRoutes:report.routes.filter(r=>r.status!==200),layouts:report.results.map(r=>({name:r.name,overflow:r.layout.overflow,words:r.layout.words.length})),reduced:report.reduced,nojs:report.nojs},null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
