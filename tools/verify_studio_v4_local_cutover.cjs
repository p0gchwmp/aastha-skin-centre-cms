// One synthetic WhatsApp draft, intercepted in-browser; no message is sent.
const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs/promises'),path=require('node:path');
const out=path.resolve('audit-artifacts/release-consolidation-2026-11-18');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 const report={origin:'http://127.0.0.1:9021',errors:[],failures:[],externalRequestsBlocked:0,
   nativeZoom:'UNVERIFIED',physicalHandset:'UNVERIFIED',screenReader:'UNVERIFIED',
   scope:'Fresh PostgreSQL; release-default V4, no private cinematic/media review flags'};
 try {
  const context=await browser.newContext({viewport:{width:390,height:800},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  await context.route('**/*',route=>{const u=new URL(route.request().url());
   if(u.hostname==='127.0.0.1')return route.continue();report.externalRequestsBlocked++;return route.abort();});
  await context.addInitScript(()=>{window.__drafts=[];window.open=(url,target,features)=>{
   const u=new URL(url);window.__drafts.push({host:u.hostname,isDraft:u.searchParams.has('text'),target,
    privacy:features.includes('noopener')&&features.includes('noreferrer'),requestWording:u.searchParams.get('text').includes('Appointment request')});return null;};});
  const p=await context.newPage();
  p.on('pageerror',e=>report.errors.push(e.message));
  p.on('response',r=>{if(r.status()>=400)report.failures.push({status:r.status(),path:new URL(r.url()).pathname});});
  await p.goto(report.origin+'/book-appointment/',{waitUntil:'networkidle'});
  const form=p.locator('[data-appointment-form]');
  await form.locator('[name=name]').fill('Local QA');await form.locator('[name=mobile]').fill('9000000000');
  await form.locator('[name=clinic]').selectOption({label:'Karan Nagar'});
  await form.locator('[name=concern]').selectOption({index:1});
  await form.locator('[type=submit]').tap();assert.equal(await p.evaluate(()=>window.__drafts.length),0);
  await form.locator('[name=consent]').check();await form.locator('[type=submit]').tap();
  await p.waitForFunction(()=>window.__drafts.length===1);
  const drafts=await p.evaluate(()=>window.__drafts);assert.equal(drafts.length,1);
  assert(drafts[0].isDraft&&drafts[0].requestWording&&drafts[0].privacy&&drafts[0].host==='wa.me');
  report.booking={withoutConsent:0,withConsent:1,drafts,externalWhatsAppNavigation:0,messageSent:false};
  assert(!new URL(p.url()).search);assert.equal(await p.locator('body').evaluate(e=>e.scrollWidth>innerWidth),false);
  await p.reload({waitUntil:'networkidle'});await p.evaluate(()=>scrollTo(0,0));
  await p.screenshot({path:path.join(out,'release-default-booking-390.png')});
  await p.setViewportSize({width:1440,height:900});
  await p.screenshot({path:path.join(out,'release-default-booking-1440.png')});
  await p.setViewportSize({width:390,height:800});
  await p.goto(report.origin+'/',{waitUntil:'networkidle'});
  assert.equal(await p.locator('[data-v4]').count()>0,true);
  report.defaultPrivateControllers={atlas:await p.locator('#skin-atlas').evaluate(e=>!!e.careAtlasController).catch(()=>false),
    cinematicImages:await p.locator('img[src*="__cinematic-review"]').count()};
  await p.screenshot({path:path.join(out,'release-default-home-390.png')});
  report.health=await (await p.request.get(report.origin+'/healthz/')).json();assert.equal(report.health.status,'ok');
  const preview={origin:'http://127.0.0.1:9023',scope:'Current copied-fixture private preview availability; existing source-bound screenshots reused',routes:[]};
  for(const route of ['/','/treatments/fractional-co2-laser/','/blog/post-acne-dark-marks/',
    '/conditions/','/treatments/','/dr-cheena-langer/','/locations/karan-nagar/','/locations/paloura/',
    '/book-appointment/','/contact/','/search/','/not-a-published-page/']){
    const r=await p.request.get(preview.origin+route);assert.equal(r.status(),route.includes('not-a-published')?404:200);
    preview.routes.push({route,status:r.status()});
  }
  // Check that this link really reaches the accepted private architecture.
  const v=await browser.newContext({viewport:{width:390,height:800},reducedMotion:'reduce'});
  await v.route('**/*',r=>new URL(r.request().url()).hostname==='127.0.0.1'?r.continue():r.abort());
  const q=await v.newPage();await q.goto(preview.origin+'/');
  await q.waitForFunction(()=>!!document.querySelector('#skin-atlas')?.careAtlasController);
  await q.goto(preview.origin+'/treatments/fractional-co2-laser/');
  await q.waitForFunction(()=>!!document.querySelector('[data-v7-folio]')?.clinicalFolioController);
  await q.goto(preview.origin+'/blog/post-acne-dark-marks/');
  await q.waitForFunction(()=>!!document.querySelector('[data-reading-room]')?.readingRoomController);
  preview.controllers={atlas:true,folio:true,readingRoom:true};await v.close();
  await fs.writeFile(path.join(out,'local-preview-check.json'),JSON.stringify(preview,null,2));
  await context.close();assert.equal(report.errors.length,0);assert.equal(report.failures.length,0);
 }finally{await browser.close();await fs.writeFile(path.join(out,'browser-cutover.json'),JSON.stringify(report,null,2));}
 console.log('One consented draft prepared and intercepted; zero external WhatsApp navigation.');
})().catch(e=>{console.error(e);process.exitCode=1});
