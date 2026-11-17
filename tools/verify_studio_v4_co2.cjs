const {chromium}=require('playwright');
const {default:AxeBuilder}=require('@axe-core/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const origin=process.env.CO2_ORIGIN||'http://127.0.0.1:8992',route='/treatments/fractional-co2-laser/';
const out=process.argv[2]||'audit-artifacts/fractional-co2-artwork-pilot-2026-11-17/browser';
const report={sourceSha:process.env.STUDIO_SOURCE_SHA||'working',layouts:[],sources:[],journeys:[],errors:[],failedNetwork:[],physicalDevice:'UNVERIFIED; emulated touch only',nativeZoom:'UNVERIFIED'};
function watch(p){p.on('pageerror',e=>report.errors.push(e.message));p.on('console',m=>{if(m.type()==='error')report.errors.push(m.text())});p.on('response',r=>{if(r.status()>=400)report.failedNetwork.push({url:r.url(),status:r.status()})});p.on('requestfailed',r=>report.failedNetwork.push({url:r.url(),error:r.failure()?.errorText}))}
async function context(b,options={}){
 const c=await b.newContext(options);
 await c.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
 await c.addInitScript(()=>{window.__shifts=[];window.__writes=[];new PerformanceObserver(list=>list.getEntries().forEach(e=>window.__shifts.push({value:e.value,recent:e.hadRecentInput}))).observe({type:'layout-shift',buffered:true});const set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){window.__writes.push({key:k,value:v});return set.call(this,k,v)}});
 return c;
}
async function ready(p,js=true){await p.goto(origin+route);await p.evaluate(async()=>{await document.fonts.ready;document.querySelectorAll('img').forEach(i=>i.loading='eager');await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))});if(js)await p.waitForFunction(()=>document.querySelector('[data-page-artwork=co2]')?.pageArtworkController)}
async function axe(p){return(await new AxeBuilder({page:p}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze()).violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)}))}
const state=p=>p.locator('[data-page-artwork=co2]').evaluate(e=>e.pageArtworkController.snapshot());
async function open(p,touch=false){const o=p.locator('[data-page-art-open]');await o.evaluate(e=>e.scrollIntoView({block:'center'}));if(touch)await o.tap();else await o.click();await p.locator('[data-page-art-full]').evaluate(i=>i.decode());await p.waitForTimeout(500)}
async function capture(p,name){await p.screenshot({path:path.join(out,name+'.png')})}
async function pan(p,c){const rect=await p.locator('.v10-art-dialog-image').boundingBox(),session=await c.newCDPSession(p);let x=rect.x+rect.width*.8,y=rect.y+Math.min(80,rect.height*.5);await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});for(let n=1;n<=6;n++){await session.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-n*25,y}]});await p.waitForTimeout(45)}await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await session.detach();await p.waitForTimeout(200)}
async function layouts(b){
 for(const width of[1440,768,390,320]){
  const c=await context(b,{viewport:{width,height:900},reducedMotion:'reduce'}),p=await c.newPage();watch(p);await ready(p);
  const row={width,pageAxe:await axe(p),geometry:await p.evaluate(()=>({overflow:document.documentElement.scrollWidth-innerWidth,cls:window.__shifts.filter(e=>!e.recent).reduce((a,e)=>a+e.value,0),readBottom:document.querySelector('.v4-read-start').getBoundingClientRect().bottom,imageTop:document.querySelector('.v10-art-window').getBoundingClientRect().top}))};
  assert.equal(row.pageAxe.length,0,JSON.stringify(row.pageAxe));assert.equal(row.geometry.overflow,0);assert(row.geometry.cls<.1);if(width<=1100)assert(row.geometry.readBottom<=row.geometry.imageTop);
  await capture(p,'page-'+width);await open(p);row.dialogAxe=await axe(p);assert.equal(row.dialogAxe.length,0,JSON.stringify(row.dialogAxe));await capture(p,'inspection-'+width);await p.keyboard.press('Escape');assert(await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement));report.layouts.push(row);await c.close();
 }
}
async function sources(b){for(const width of[320,390,768,1440])for(const dpr of[1,2,3]){
 const c=await context(b,{viewport:{width,height:900},deviceScaleFactor:dpr,reducedMotion:'reduce'}),p=await c.newPage(),requests=[];watch(p);p.on('request',r=>{if(r.url().includes('/__co2-artwork/'))requests.push(r.url())});await ready(p);
 const image=await p.locator('.v10-art-window img').evaluate(i=>({src:i.currentSrc,displayWidth:i.clientWidth,displayHeight:i.clientHeight,fit:getComputedStyle(i).objectFit}));
 const selected=Number(image.src.match(/\/(\d+)\.avif$/)?.[1]);assert(selected);assert.equal(image.fit,'contain');assert(Math.abs(image.displayWidth/image.displayHeight-1122/1402)<.01);if(width<=700)assert(selected<=800);assert.equal(new Set(requests).size,1);
 report.sources.push({width,dpr,selected,...image,requests});await c.close();
}}
async function movie(b,name,options,journey){
 const c=await context(b,{...options,recordVideo:{dir:path.join(out,'video-raw'),size:options.viewport}}),p=await c.newPage();watch(p);const video=p.video();
 try{await journey(p,c);await p.waitForTimeout(700)}finally{await p.close();await c.close();await video.saveAs(path.join(out,name+'.webm'))}
}
async function journeys(b){
 await movie(b,'desktop-inspection',{viewport:{width:1440,height:900}},async(p)=>{
  await ready(p);await p.waitForTimeout(800);await p.locator('[data-page-artwork]').scrollIntoViewIfNeeded();await p.waitForTimeout(900);await open(p);await p.waitForTimeout(900);await p.locator('[data-page-art-texture]').click();await p.locator('.v10-art-dialog-image').evaluate(e=>e.scrollTo({left:300,top:180}));await p.waitForTimeout(1200);await p.locator('[data-page-art-texture]').click();await p.waitForTimeout(700);await p.locator('[data-page-art-close]').click();assert(await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement));await p.locator('.v4-read-start').click();await p.waitForTimeout(1000);assert.equal(new URL(p.url()).hash,'#published-guide');report.journeys.push({name:'mouse inspection/detail/fit/close/read',passed:true});
 });
 await movie(b,'mobile-inspection',{viewport:{width:390,height:667},hasTouch:true,isMobile:true},async(p,c)=>{
  await ready(p);await p.waitForTimeout(900);await p.locator('[data-page-artwork]').scrollIntoViewIfNeeded();await p.waitForTimeout(800);await open(p,true);await p.waitForTimeout(700);await p.locator('[data-page-art-texture]').tap();await pan(p,c);await p.waitForTimeout(800);await p.locator('[data-page-art-texture]').tap();await p.waitForTimeout(700);await p.locator('[data-page-art-close]').tap();assert(!(await state(p)).dialogOpen);assert(await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement));await p.locator('.v4-read-start').tap();await p.waitForTimeout(900);assert.equal(new URL(p.url()).hash,'#published-guide');report.journeys.push({name:'emulated-touch full mobile journey',passed:true});
 });
 const c=await context(b,{viewport:{width:390,height:480},hasTouch:true,isMobile:true,reducedMotion:'reduce'}),p=await c.newPage();watch(p);await ready(p);
 for(let n=0;n<80&&!await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement);n++)await p.keyboard.press('Tab');
 assert(await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement));const focusedOpener=await p.locator('[data-page-art-open]').evaluate(e=>{const r=e.getBoundingClientRect(),dock=document.querySelector('.st-mobile-contact').getBoundingClientRect();return{top:r.top,bottom:r.bottom,dockTop:dock.top,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}});assert(focusedOpener.hit&&focusedOpener.bottom<=focusedOpener.dockTop);report.journeys.push({name:'native keyboard focus clears fixed dock',focusedOpener});await p.keyboard.press('Enter');await p.locator('[data-page-art-full]').evaluate(i=>i.decode());await p.waitForTimeout(400);
 assert((await state(p)).dialogOpen);const keyboardFocus=[];for(let n=0;n<7;n++){await p.keyboard.press('Tab');const focus=await p.evaluate(()=>({inDialog:document.querySelector('dialog').contains(document.activeElement),hasDocumentFocus:document.hasFocus(),tag:document.activeElement.tagName}));assert(focus.inDialog||(!focus.hasDocumentFocus&&focus.tag==='BODY'),'No focus on background document controls');keyboardFocus.push(focus)}
 await capture(p,'keyboard-short-screen');await p.keyboard.press('Escape');assert(await p.locator('[data-page-art-open]').evaluate(e=>e===document.activeElement));report.journeys.push({name:'keyboard Tab/Enter/native modal navigation/Escape/return',focus:keyboardFocus,passed:true});
 await open(p,true);assert(!(await state(p)).engineLoaded);assert.equal((await state(p)).tweens,0);await capture(p,'reduced-motion');await p.locator('[data-page-art-close]').tap();await p.addStyleTag({content:'html{font-size:200% !important}'});await open(p,true);
 const close=await p.locator('[data-page-art-close]').evaluate(e=>{const r=e.getBoundingClientRect();return{top:r.top,bottom:r.bottom,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}});assert(close.hit&&close.top>=0&&close.bottom<=480);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);await capture(p,'large-text-short-screen');await p.locator('[data-page-art-close]').tap();
 const privacy=await p.evaluate(()=>({url:location.href,writes:window.__writes}));assert(!new URL(privacy.url).search);assert(privacy.writes.every(w=>/motion|pause/i.test(w.key)));await p.evaluate(()=>document.querySelector('[data-page-artwork]').pageArtworkController.destroy());const dead=await state(p);assert(dead.disposed&&!dead.dialogOpen&&!dead.observer&&!dead.raf&&!dead.tweens);report.journeys.push({name:'reduced-motion,200% text,short-screen close,privacy,cleanup',close,privacy,dead});await c.close();
 const pausedContext=await context(b,{viewport:{width:1440,height:900}}),pausedPage=await pausedContext.newPage();watch(pausedPage);await ready(pausedPage);await pausedPage.locator('[data-st-pause]').click();await open(pausedPage);const paused=await state(pausedPage);assert(!paused.engineLoaded&&!paused.tweens);report.journeys.push({name:'global Pause suppresses inspection fade',paused});await pausedContext.close();
 const nojs=await context(b,{viewport:{width:320,height:700},javaScriptEnabled:false}),q=await nojs.newPage();watch(q);await ready(q,false);assert(await q.locator('[data-page-art-open]').isHidden());assert(await q.locator('.v10-art-window img').evaluate(i=>i.complete&&i.naturalWidth>0));await capture(q,'no-javascript');await q.locator('.v4-read-start').click();assert.equal(new URL(q.url()).hash,'#published-guide');assert((await q.locator('article.st-prose').textContent()).length>500);report.journeys.push({name:'no-JavaScript artwork,original link and complete clinical reading',passed:true});await nojs.close();
}
async function dockAccess(b){
 const c=await context(b,{viewport:{width:320,height:568},isMobile:true,hasTouch:true,reducedMotion:'reduce'}),p=await c.newPage();watch(p);await ready(p);
 const caption=p.locator('.v10-art-study > figcaption > p');await caption.evaluate(e=>e.scrollIntoView({block:'center'}));
 const geometry=await caption.evaluate(e=>{const r=e.getBoundingClientRect(),d=document.querySelector('.st-mobile-contact').getBoundingClientRect();return{top:r.top,bottom:r.bottom,dockTop:d.top,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}});
 assert(geometry.top>=0&&geometry.bottom<=geometry.dockTop&&geometry.hit);await capture(p,'320-short-caption-clearance');await open(p,true);await p.locator('[data-page-art-close]').tap();assert(!(await state(p)).dialogOpen);
 await p.locator('.v4-read-start').tap();assert.equal(new URL(p.url()).hash,'#published-guide');report.journeys.push({name:'320px emulated-touch short-screen caption/dock/inspection/dismiss/read',geometry,passed:true});await c.close();
}
(async()=>{await fs.mkdir(out,{recursive:true});const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});try{
 for(const test of[layouts,sources,journeys,dockAccess])await test(b);
 assert.equal(report.errors.length,0,JSON.stringify(report.errors));assert.equal(report.failedNetwork.length,0,JSON.stringify(report.failedNetwork));
}finally{await b.close();await fs.writeFile(path.join(out,'browser-report.json'),JSON.stringify(report,null,2))}})().catch(e=>{console.error(e);process.exitCode=1});
