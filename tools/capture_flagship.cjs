/* Repeatable public-fixture browser verification and review captures. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { execSync } = require('node:child_process');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const { AxeBuilder } = require(process.env.AXE_MODULE || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/@axe-core/playwright');
const origin = process.env.FLAGSHIP_ORIGIN || 'http://127.0.0.1:8011';
const out = path.resolve(process.env.FLAGSHIP_CAPTURE_DIR || 'audit-artifacts/flagship-review');
const url = origin + '/?prototype=flagship';
fs.mkdirSync(out, { recursive: true });
const report = { status:'running', sourceSha:execSync('git rev-parse HEAD',{encoding:'utf8'}).trim(), trackedSourceDirty:!!execSync('git diff --name-only',{encoding:'utf8'}).trim(), origin, sizes:[], axe:[], routes:[], errors:[], resourceErrors:[], started:new Date().toISOString() };
const save = () => fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(report,null,2));
save();
const rect = el => el.getBoundingClientRect().toJSON();
const screenshot = (page,name,fullPage=false) => page.screenshot({path:path.join(out,name+'.png'),fullPage});
const audit = async(page,name) => {
 const a=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
 report.axe.push({name,violations:a.violations,incomplete:a.incomplete.map(x=>x.id)});
};
const jump = async(page,selector,block='start') => { await page.locator(selector).evaluate((e,align)=>e.scrollIntoView({block:align,behavior:'instant'}),block); await page.waitForTimeout(120); };
const ready = async page => { await page.goto(url,{waitUntil:'networkidle'});await page.evaluate(()=>document.fonts.ready);await page.waitForFunction(()=>document.querySelector('[data-flagship]')?.dataset.ready==='true'); };
async function recordVideo(browser, name, mobile, demo) {
 const context=await browser.newContext({viewport:mobile?{width:390,height:844}:{width:1440,height:900},isMobile:mobile,hasTouch:mobile,recordVideo:{dir:path.join(out,'recordings'),size:mobile?{width:390,height:844}:{width:1440,height:900}}});
 const page=await context.newPage();await ready(page);
 const glide=async selector=>{const target=await page.locator(selector).evaluate(e=>e.getBoundingClientRect().top+scrollY-Math.max(44,(parseFloat(getComputedStyle(e).scrollMarginTop)||0)+(parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||0)));const start=await page.evaluate(()=>scrollY);for(let i=1;i<=16;i++){const t=i/16;await page.evaluate(y=>scrollTo(0,y),start+(target-start)*(1-Math.pow(1-t,3)));await page.waitForTimeout(45);}await page.waitForTimeout(350);};
 const choose=async key=>{const el=page.locator(`[data-concern="${key}"]`);if(mobile)await el.tap();else await el.click();await page.waitForTimeout(500);};
 await page.waitForTimeout(700);
 if(demo==='hero-marquee'||!demo){for(let i=0;i<9;i++){await page.mouse.wheel(0,mobile?65:90);await page.waitForTimeout(90);}await glide('[data-marquee]');await page.waitForTimeout(700);}
 if(demo==='atlas'||!demo){await glide('#skin-atlas');await choose('hair');await choose('pigment');await choose('acne');if(!mobile){await page.mouse.wheel(0,500);await page.waitForTimeout(700);}}
 if(demo==='exhibition'||!demo){await glide('#treatment-exhibition');const rail=page.locator('[data-rail]');const box=await rail.boundingBox();if(mobile){await rail.evaluate(e=>e.scrollBy({left:260,behavior:'smooth'}));await page.waitForTimeout(500);await page.locator('[data-rail-next]').tap();}else{await page.mouse.move(box.x+box.width*.65,Math.min(780,box.y+200));await page.mouse.down();await page.mouse.move(box.x+box.width*.3,Math.min(780,box.y+200),{steps:20});await page.mouse.up();await page.locator('[data-rail-next]').click();}await page.waitForTimeout(700);}
 if(!demo){await glide('#the-doctor');await page.waitForTimeout(600);}
 if(demo==='care'||!demo){await glide('#care-experience');for(let i=1;i<=5;i++){await glide('#care-'+i);await page.waitForTimeout(500);}}
 if(!demo){for(const selector of ['#practice-scope','#skin-notes','#our-clinics']){await glide(selector);await page.waitForTimeout(650);}await page.locator('[data-clinic-choice="paloura"]').click();await page.waitForTimeout(650);await glide('#before-your-visit');await page.locator('.fl-faq summary').first().click();await page.waitForTimeout(650);await glide('.fl-close');await page.waitForTimeout(800);await glide('.fl-footer');}
 const video=page.video();await context.close();fs.copyFileSync(await video.path(),path.join(out,name+'.webm'));
}
(async()=>{
 const browser=await chromium.launch({headless:true});
 for(const [name,width,height] of [['desktop',1440,900],['desktop-tall',1440,1000],['tablet',768,1024],['mobile',390,844],['mobile-small',360,800]]){
  const context=await browser.newContext({viewport:{width,height},isMobile:width<600,hasTouch:width<600});const page=await context.newPage();
  page.on('pageerror',e=>report.errors.push({name,message:e.message}));page.on('response',r=>{if(r.status()>=400)report.resourceErrors.push({name,url:r.url(),status:r.status()});});
  await ready(page);await screenshot(page,name+'-cover');await audit(page,name+'-cover');
  const layout=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,h1:document.querySelectorAll('h1').length,chapters:document.querySelectorAll('[data-chapter]').length,portrait:{source:document.querySelector('.fl-hero-portrait img').currentSrc,width:document.querySelector('.fl-hero-portrait img').getBoundingClientRect().width,naturalWidth:document.querySelector('.fl-hero-portrait img').naturalWidth},canonical:document.querySelector('link[rel=canonical]').href,robots:document.querySelector('meta[name=robots]').content,description:document.querySelector('meta[name=description]').content,schema:JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)}));
  await jump(page,'#skin-atlas');await screenshot(page,name+'-atlas');await audit(page,name+'-atlas');
  const choices=[];
  for(const key of ['acne','pigment','hair','medical','laser','aesthetic']){
   const choice=page.locator(`[data-concern="${key}"]`);if(width<600)await choice.tap();else await choice.click();await page.waitForTimeout(270);
   const panel=page.locator(`[data-concern-panel="${key}"]`);assert(await panel.isVisible());
   choices.push({key,expanded:await choice.getAttribute('aria-expanded'),links:await panel.locator('li a').evaluateAll(es=>es.map(e=>({title:e.textContent.trim(),href:e.getAttribute('href')})))});
   if(key==='hair'){await screenshot(page,name+'-atlas-hair');await audit(page,name+'-atlas-hair');}
  }
  const first=page.locator('[data-concern="acne"]');await first.focus();await page.keyboard.press('ArrowRight');const keyboard=await page.locator('[data-concern="pigment"]').evaluate(e=>e===document.activeElement&&e.getAttribute('aria-expanded')==='true');assert(keyboard);
  await jump(page,'#treatment-exhibition');await screenshot(page,name+'-exhibition');
  const rail=page.locator('[data-rail]');await rail.focus();await page.keyboard.press('End');await page.waitForTimeout(100);const keyboardRailEnd=await rail.evaluate(e=>e.scrollLeft/(e.scrollWidth-e.clientWidth));assert(keyboardRailEnd>.95);await page.keyboard.press('Home');await page.waitForTimeout(100);
  const keyboardPhotoTransition=await rail.locator('img').first().evaluate(e=>getComputedStyle(e).transitionDuration);assert.equal(keyboardPhotoTransition,'0s');
  let dragNoNavigation=null;
  if(width>=1000){const link=rail.locator('a').first();await link.scrollIntoViewIfNeeded();const box=await link.boundingBox();const before=page.url();await page.mouse.move(box.x+Math.min(250,box.width*.7),box.y+box.height/2);await page.mouse.down();await page.mouse.move(box.x+Math.min(250,box.width*.7)-160,box.y+box.height/2,{steps:12});await page.mouse.up();await page.waitForTimeout(180);dragNoNavigation=page.url()===before;assert(dragNoNavigation);}
  const care=[];for(let i=1;i<=5;i++){await page.locator('#care-'+i).evaluate(e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-innerHeight*.35));await page.waitForTimeout(120);await page.waitForFunction(index=>document.querySelector('[data-care-words] span').textContent===document.querySelectorAll('[data-care] nav a')[index].getAttribute('aria-label'),i-1);care.push(await page.locator('[data-care-words] span').innerText());if(i===3)await screenshot(page,name+'-care-active');}
  await jump(page,'#our-clinics');await page.locator('[data-clinic-choice="paloura"]').click();await page.waitForTimeout(270);assert(await page.locator('[data-clinic-panel="paloura"]').isVisible());await screenshot(page,name+'-clinics-paloura');
  const mapLinks=await page.locator('[data-clinic-panel] a[href^="https://maps"]').evaluateAll(es=>es.map(e=>e.href));assert.equal(mapLinks.length,2);
  await jump(page,'#before-your-visit');await page.locator('.fl-faq summary').first().click();const faq=await page.locator('.fl-faq details').first().getAttribute('open');assert.notEqual(faq,null);assert(await page.locator('.fl-faq details p').first().isVisible());await screenshot(page,name+'-faq-open');
  let menu=null;if(width<=1000){await page.evaluate(()=>scrollTo(0,0));await page.locator('.fl-menu summary').click();await page.locator('.fl-menu a[href="#our-clinics"]').click();menu=await page.locator('.fl-menu').evaluate(e=>!e.open);assert(menu);}
  const links=await page.locator('a[href^="/"]').evaluateAll(es=>[...new Set(es.map(e=>e.getAttribute('href')))]);for(const href of links)if(!report.routes.some(r=>r.href===href)){const r=await page.request.get(origin+href);report.routes.push({href,status:r.status()});}
  // The full-page evidence is the default reading state, not the last test selection.
  await ready(page);await page.locator('img[loading=lazy]').evaluateAll(es=>es.forEach(e=>e.loading='eager'));
  for(const chapter of await page.locator('[data-chapter]').all()){await chapter.evaluate(e=>e.scrollIntoView({behavior:'instant',block:'start'}));await page.waitForTimeout(80);}
  await page.evaluate(()=>Promise.allSettled([...document.images].map(i=>i.decode())));await page.evaluate(()=>scrollTo(0,0));await page.waitForTimeout(180);await screenshot(page,name+'-full',true);
  const broken=await page.locator('img').evaluateAll(es=>es.filter(e=>!e.naturalWidth).map(e=>e.src));assert.equal(broken.length,0);assert(!layout.overflow&&layout.h1===1);
  report.sizes.push({name,layout,choices,keyboard,keyboardRailEnd,keyboardPhotoTransition,dragNoNavigation,care,mapLinks,faqOpen:true,mobileMenuClosed:menu,brokenImages:broken});await context.close();save();
 }
 const reduced=await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'});const rp=await reduced.newPage();await ready(rp);await jump(rp,'#skin-atlas');report.reduced=await rp.evaluate(()=>({pinning:document.querySelector('[data-flagship]').classList.contains('has-motion'),running:document.getAnimations().filter(a=>a.playState==='running').length,marquee:document.querySelector('[data-marquee]').classList.contains('is-running')}));assert(!report.reduced.pinning&&!report.reduced.running&&!report.reduced.marquee);await screenshot(rp,'reduced-motion');await reduced.close();
 const nojs=await browser.newContext({viewport:{width:390,height:844},javaScriptEnabled:false});const np=await nojs.newPage();await np.goto(url,{waitUntil:'networkidle'});report.nojs={atlas:await np.locator('[data-concern-panel]:visible').count(),clinics:await np.locator('[data-clinic-panel]:visible').count(),guides:await np.locator('[data-concern-panel] li a').count(),care:await np.locator('[data-care-step]:visible').count(),primary:await np.locator('.fl-hero-copy .fl-button').isVisible()};assert.equal(report.nojs.atlas,6);assert.equal(report.nojs.clinics,2);assert.equal(report.nojs.care,5);await screenshot(np,'no-javascript-mobile',true);await nojs.close();
 const pause=await browser.newPage({viewport:{width:1440,height:900}});await ready(pause);await jump(pause,'#skin-atlas');await pause.mouse.wheel(0,280);await pause.waitForTimeout(100);const before=await pause.evaluate(()=>({y:scrollY,h:document.documentElement.scrollHeight}));{const box=await pause.locator('[data-motion-toggle]').boundingBox();await pause.mouse.click(box.x+box.width/2,box.y+box.height/2);}const after=await pause.evaluate(()=>({y:scrollY,h:document.documentElement.scrollHeight,paused:document.querySelector('[data-motion-toggle]').getAttribute('aria-pressed'),running:document.querySelector('[data-marquee]').classList.contains('is-running')}));report.pause={before,after,geometryStable:before.h===after.h&&Math.abs(before.y-after.y)<2};assert(report.pause.geometryStable&&after.paused==='true'&&!after.running);{const box=await pause.locator('[data-motion-toggle]').boundingBox();await pause.mouse.click(box.x+box.width/2,box.y+box.height/2);}await pause.close();
 const historyPage=await browser.newPage();await ready(historyPage);await jump(historyPage,'#skin-atlas');const destination=await historyPage.locator('[data-concern-panel="acne"] li a').first().getAttribute('href');await historyPage.goto(origin+destination,{waitUntil:'networkidle'});await historyPage.goBack({waitUntil:'networkidle'});await historyPage.waitForFunction(()=>document.querySelector('[data-flagship]')?.dataset.ready==='true');await historyPage.mouse.wheel(0,150);await historyPage.waitForTimeout(150);report.backNavigation=await historyPage.evaluate(()=>({url:location.href,ready:document.querySelector('[data-flagship]').dataset.ready,progress:document.querySelector('[data-page-progress]').style.transform,motionControls:!!document.querySelector('[data-motion-toggle]')}));assert(report.backNavigation.ready==='true'&&report.backNavigation.progress.includes('scaleX')&&report.backNavigation.motionControls);await historyPage.close();
 for(const prototype of ['v5-1','v5','v4','v3','living-skin','direction1','direction2']){const p=await browser.newPage();const r=await p.goto(origin+'/?prototype='+prototype,{waitUntil:'domcontentloaded'});report.routes.push({href:'/?prototype='+prototype,status:r.status(),flagshipAbsent:await p.locator('[data-flagship]').count()===0});await p.close();}
 for(const route of ['/book-appointment/','/dr-cheena-langer/','/locations/','/locations/karan-nagar/','/locations/paloura/','/admin/']){const p=await browser.newPage();const r=await p.request.get(origin+route);report.routes.push({href:route,status:r.status()});await p.close();}
 assert.equal(report.errors.length,0);assert.equal(report.resourceErrors.length,0);assert(report.routes.every(r=>r.status===200));assert.equal(report.axe.reduce((n,a)=>n+a.violations.length,0),0);
 if(process.argv.includes('--record')){for(const [name,mobile,demo]of[['desktop-walkthrough',false,null],['mobile-walkthrough',true,null],['hero-marquee-demo',false,'hero-marquee'],['atlas-demo',false,'atlas'],['exhibition-demo',false,'exhibition'],['care-demo',false,'care']])await recordVideo(browser,name,mobile,demo);}
 report.status='complete';report.finished=new Date().toISOString();save();await browser.close();console.log(JSON.stringify({status:report.status,sourceSha:report.sourceSha,viewports:report.sizes.length,axeStates:report.axe.length,axeViolations:report.axe.reduce((n,a)=>n+a.violations.length,0),routes:report.routes.length,errors:report.errors,pause:report.pause,reduced:report.reduced,nojs:report.nojs},null,2));
})().catch(error=>{report.status='failed';report.failure=error.stack;save();console.error(error);process.exit(1);});
