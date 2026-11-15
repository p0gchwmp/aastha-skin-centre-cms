const {chromium}=require('playwright');
const {default:AxeBuilder}=require('@axe-core/playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const origin=process.env.STUDIO_REVIEW_ORIGIN||'http://127.0.0.1:8867';
const out=process.argv[2]||'audit-artifacts/folio-creative-correction';
const route='/treatments/fractional-co2-laser/';
const report={origin,sourceSha:process.env.STUDIO_SOURCE_SHA||'working',layouts:[],journeys:[],failures:[],console:[],network:[]};
const stats=p=>p.locator('[data-v7-folio]').evaluate(el=>el.clinicalFolioController.snapshot());
async function session(browser,options={}){
 const c=await browser.newContext(options);
 await c.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
 await c.addInitScript(()=>{
  const observerSets=[];const IO=window.IntersectionObserver;
  window.IntersectionObserver=class extends IO {constructor(callback,options){super(callback,options);this.nodes=new Set();observerSets.push(this)}observe(n){this.nodes.add(n);return super.observe(n)}unobserve(n){this.nodes.delete(n);return super.unobserve(n)}disconnect(){this.nodes.clear();return super.disconnect()}};
  window.__folioObserved=()=>observerSets.flatMap(o=>[...o.nodes]).filter(n=>n.matches('[data-v7-folio]')).length;
  window.__folioShifts=[];window.__folioStorage=[];window.__folioCopies=[];
  new PerformanceObserver(list=>{for(const e of list.getEntries())window.__folioShifts.push({value:e.value,recentInput:e.hadRecentInput});}).observe({type:'layout-shift',buffered:true});
  const native=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){window.__folioStorage.push({key,value});return native.call(this,key,value)};
  Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.__folioCopies.push(text)}}});
 });return c;
}
function watch(p,scenario){
 p.on('pageerror',e=>report.console.push({scenario,type:'pageerror',text:e.message}));
 p.on('console',m=>{if(m.type()==='error')report.console.push({scenario,type:'console',text:m.text()})});
 p.on('response',r=>report.network.push({scenario,status:r.status(),type:r.request().resourceType(),method:r.request().method(),hasBody:!!r.request().postData(),url:r.url()}));
 p.on('requestfailed',r=>report.network.push({scenario,url:r.url(),failure:r.failure()?.errorText}));
}
async function place(p){await p.locator('[data-v7-folio]').evaluate(el=>scrollTo({top:el.getBoundingClientRect().top+scrollY-20,behavior:'instant'}))}
async function ready(p){await p.goto(origin+route);await place(p);await p.waitForFunction(()=>document.querySelector('[data-v7-folio]')?.clinicalFolioController);}
async function shot(p,name){await p.screenshot({path:path.join(out,'after',name+'.png')})}
async function audit(p){const a=await new AxeBuilder({page:p}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();return a.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}
async function mouseDrag(p,selector,dx,dy=0){
 const r=await p.locator(selector).boundingBox(),x=r.x+r.width/2,y=r.y+r.height/2;
 await p.mouse.move(x,y);await p.mouse.down();
 for(let i=1;i<=16;i++){await p.mouse.move(x+dx*i/16,y+dy*i/16);await p.waitForTimeout(18)}
 const middle=await stats(p);await p.mouse.up();await p.waitForTimeout(500);return middle;
}
async function touchDrag(p,selector,dy){
 const client=await p.context().newCDPSession(p),r=await p.locator(selector).boundingBox();
 const x=r.x+r.width/2,y=r.y+r.height/2;
 await client.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});
 for(let i=1;i<=18;i++){await client.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y:y+dy*i/18,id:1}]});await p.waitForTimeout(20)}
 const middle=await stats(p);await client.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(480);await client.detach();return middle;
}
async function traces(p){return p.evaluate(()=>({shifts:window.__folioShifts,storage:window.__folioStorage,copies:window.__folioCopies.length,href:location.href}))}
async function capture(browser){
 for(const width of [1440,768,390,320]){
  const c=await session(browser,{viewport:{width,height:900},reducedMotion:'reduce',hasTouch:width<=390});
  const p=await c.newPage();watch(p,'layout-'+width);await ready(p);await p.evaluate(()=>document.fonts.ready);await place(p);
  const f=p.locator('[data-v7-folio]');await shot(p,'folio-'+width);await f.screenshot({path:path.join(out,'after','folio-'+width+'-full.png')});
  const row=await f.evaluate(el=>({width:innerWidth,folioWidth:el.clientWidth,overflow:document.documentElement.scrollWidth-innerWidth,checklists:document.querySelectorAll('[data-v3-reading-points]').length,oldCanvas:document.querySelectorAll('[data-v4-visit-leaf]').length,prosePresent:!!document.querySelector('article.st-prose h2'),broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth).length}));
  row.axe=await audit(p);report.layouts.push(row);assert.equal((await stats(p)).engineLoaded,false);assert.equal((await stats(p)).progress,1);
  if(width<=390){
   await p.locator('[data-folio-sheet-open]').tap();await shot(p,'sheet-reading-'+width);assert.equal(await p.locator('dialog:modal').count(),1);
   await p.locator('[data-folio-sheet-expand]').tap();await shot(p,'sheet-expanded-'+width);
   const checks=await audit(p);report.layouts.push({width,mode:'sheet',axe:checks});
   await p.locator('[data-folio-sheet-body]').evaluate(el=>el.scrollTop=el.scrollHeight);
   const button=p.locator('dialog [data-v3-copy-points]');await button.scrollIntoViewIfNeeded();
   const r=await button.boundingBox();assert(r.y>=0&&r.y+r.height<=900,'Last copy control remains in the safe viewport');
   await shot(p,'sheet-end-'+width);await p.keyboard.press('Escape');
   assert.equal(await p.locator('[data-v3-reading-points]').count(),1);
   assert.equal(await p.locator('[data-folio-notes-home] [data-folio-points-content]').count(),1);
   assert.equal(await p.locator('dialog :is(details,summary)').count(),0);
  }
  await c.close();
 }
}
async function desktop(browser){
 const c=await session(browser,{viewport:{width:1440,height:1000},recordVideo:{dir:path.join(out,'raw-video'),size:{width:1152,height:800}}});
 const p=await c.newPage();watch(p,'desktop');await ready(p);await p.waitForFunction(()=>document.querySelector('[data-v7-folio]').clinicalFolioController.snapshot().engineLoaded);
 await p.waitForTimeout(1100);
 await p.evaluate(()=>{window.__folioFrames=[];const start=performance.now();function step(){const h=document.querySelector('[data-v7-folio]'),j=h.querySelector('[data-folio-jacket]');window.__folioFrames.push({time:performance.now()-start,...h.clinicalFolioController.snapshot(),transform:getComputedStyle(j).transform,bounds:j.getBoundingClientRect().toJSON()});if(performance.now()-start<7000)requestAnimationFrame(step)}requestAnimationFrame(step)});
 await shot(p,'desktop-closed');const over=await mouseDrag(p,'[data-folio-drag]',-370);assert(over.progress>1&&over.progress<1.081,'Physical resistance bounds overshoot');assert.equal((await stats(p)).bookTarget,1);
 await shot(p,'desktop-open');await p.waitForTimeout(1500);
 const back=await mouseDrag(p,'[data-folio-drag]',330);assert(back.progress<.5);assert.equal((await stats(p)).bookTarget,0);await shot(p,'desktop-reclosed');
 await p.waitForTimeout(900);
 await p.locator('[data-folio-toggle]').click();await p.waitForTimeout(55);await p.locator('[data-st-pause]').evaluate(el=>el.click());assert.equal((await stats(p)).ownedTweens,0);assert.equal((await stats(p)).progress,1);
 await p.locator('[data-st-pause]').evaluate(el=>el.click());
 const toggle=p.locator('[data-folio-toggle]');await toggle.focus();await toggle.press('Enter');assert.equal((await stats(p)).ownedTweens,0);await toggle.press('Enter');assert.equal((await stats(p)).progress,1);
 await p.locator('[data-v3-reading-points] input').first().check();assert.match(await p.locator('[data-v3-points-status]').innerText(),/1 reading points selected/);
 await p.locator('[data-v3-copy-points]').click();assert.equal(await p.evaluate(()=>window.__folioCopies.length),1);
 await p.waitForTimeout(600);
 report.desktopTrace=await traces(p);assert(report.desktopTrace.storage.every(x=>x.key==='aastha-studio-motion'));
 report.bookFrames=await p.evaluate(()=>window.__folioFrames);assert(new Set(report.bookFrames.map(x=>x.transform)).size>8);
 assert.equal((await stats(p)).ownedTweens,0);
 const v=p.video();await c.close();await v.saveAs(path.join(out,'desktop-drag.webm'));
 report.journeys.push('Desktop real mouse drag, bounded resistance, release/open/close, global Pause, instant keyboard toggle, source checklist and one explicit copy.');
}
async function mobile(browser){
 const c=await session(browser,{viewport:{width:390,height:900},hasTouch:true,recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}});
 const p=await c.newPage();watch(p,'touch');await ready(p);await p.waitForFunction(()=>document.querySelector('[data-v7-folio]').clinicalFolioController.snapshot().engineLoaded);
 const before=await p.url();await p.waitForTimeout(700);await p.locator('[data-folio-sheet-open]').tap();await p.waitForTimeout(700);
 assert.equal(await p.locator('dialog [data-folio-points-content]').count(),1);assert.equal(await p.locator('[data-v3-reading-points]').count(),1);
 assert.equal(await p.locator('dialog :is(details,summary)').count(),0);
 await p.locator('dialog input').first().check();
 const drag=await touchDrag(p,'[data-folio-sheet-drag]',-340);assert(drag.sheetY<0,'Upward drag has elastic resistance');assert.equal((await stats(p)).sheetState,'expanded');await shot(p,'touch-expanded');
 await p.waitForTimeout(800);
 await p.locator('[data-folio-sheet-body]').evaluate(el=>el.scrollTop=el.scrollHeight);await p.locator('dialog [data-v3-copy-points]').tap();assert.equal(await p.evaluate(()=>window.__folioCopies.length),1);
 await p.waitForTimeout(650);
 await p.locator('[data-folio-sheet-body]').evaluate(el=>el.scrollTop=0);await touchDrag(p,'[data-folio-sheet-drag]',550);assert.equal((await stats(p)).sheetState,'closed');assert.equal(await p.locator('dialog:modal').count(),0);
 assert.equal(await p.locator('[data-folio-notes-home] input').first().isChecked(),true);
 await p.locator('[data-folio-sheet-open]').tap();await p.waitForTimeout(350);await p.keyboard.press('Escape');assert.equal(await p.locator('[data-folio-sheet-open]').evaluate(el=>el===document.activeElement),true);
 await p.waitForTimeout(600);
 report.touchTrace=await traces(p);assert.equal(report.touchTrace.href,before);assert.equal(report.touchTrace.storage.length,0);
 const video=p.video();await c.close();await video.saveAs(path.join(out,'mobile-sheet.webm'));
 report.journeys.push('Real touch sheet open, elastic upward drag, expanded reading, internal scroll/copy, downward drag dismissal, same checkbox state restored, Escape and returned focus; no note storage or URL change.');
}
async function keyboard(browser){
 const c=await session(browser,{viewport:{width:390,height:900},reducedMotion:'no-preference',recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}});
 const p=await c.newPage();watch(p,'keyboard');await ready(p);const open=p.locator('[data-folio-sheet-open]');await open.focus();await open.press('Enter');assert.equal((await stats(p)).ownedTweens,0);
 await p.waitForTimeout(650);
 for(let i=0;i<14;i++){await p.keyboard.press('Tab');assert.equal(await p.evaluate(()=>!!document.activeElement.closest('dialog')),true);await p.waitForTimeout(120)}
 const grip=p.locator('[data-folio-sheet-drag]');await grip.focus();await grip.press('ArrowUp');assert.equal((await stats(p)).sheetState,'expanded');assert.equal((await stats(p)).ownedTweens,0);
 await p.keyboard.press('Escape');assert.equal(await open.evaluate(el=>el===document.activeElement),true);await shot(p,'keyboard-restored');
 await p.waitForTimeout(600);
 const v=p.video();await c.close();await v.saveAs(path.join(out,'keyboard.webm'));report.journeys.push('Keyboard Enter opens without animation, Tab remains inside native modal, arrows resize instantly and Escape restores the trigger.');
}
async function reducedAndNoJS(browser){
 const c=await session(browser,{viewport:{width:390,height:900},reducedMotion:'reduce',recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}});
 const p=await c.newPage();watch(p,'reduced');await ready(p);assert.equal((await stats(p)).engineLoaded,false);assert.equal((await stats(p)).progress,1);
 assert.equal(await p.locator('[data-folio-drag]:visible,[data-folio-controls]:visible').count(),0);
 await p.waitForTimeout(650);await p.locator('[data-folio-sheet-open]').click();await p.waitForTimeout(650);await p.locator('[data-folio-sheet-expand]').click();await p.waitForTimeout(650);assert.equal((await stats(p)).ownedTweens,0);await p.keyboard.press('Escape');await p.waitForTimeout(650);
 const v=p.video();await c.close();await v.saveAs(path.join(out,'reduced-motion.webm'));
 const n=await session(browser,{viewport:{width:320,height:900},javaScriptEnabled:false,recordVideo:{dir:path.join(out,'raw-video'),size:{width:320,height:900}}});
 const q=await n.newPage();await q.goto(origin+route);await place(q);assert.equal(await q.locator('[data-v3-reading-points]:visible').count(),1);assert.equal(await q.locator('[data-folio-toggle]:visible').count(),0);
 await q.waitForTimeout(650);await q.locator('[data-v3-reading-points] input').first().check();await shot(q,'nojs-folio-320');await q.waitForTimeout(650);await q.locator('.v7-folio-read-guide').click();assert.match(q.url(),/#/);await shot(q,'nojs-published-section');await q.waitForTimeout(800);
 const nv=q.video();await n.close();await nv.saveAs(path.join(out,'no-javascript.webm'));report.journeys.push('Reduced motion keeps the jacket open and the sheet instantaneous without loading its engine. No JS retains one native checklist and real links into full clinical prose.');
}
async function eventCounts(cdp,expression){const value=await cdp.send('Runtime.evaluate',{expression});const result=await cdp.send('DOMDebugger.getEventListeners',{objectId:value.result.objectId});await cdp.send('Runtime.releaseObject',{objectId:value.result.objectId});return result.listeners.reduce((m,l)=>{m[l.type]=(m[l.type]||0)+1;return m},{})}
async function lifecycle(browser){
 const c=await session(browser,{viewport:{width:1440,height:1000}});const p=await c.newPage();watch(p,'lifecycle');let moduleUrl;p.on('response',r=>{if(/\/studio-v4-clinical-folio-[^/]+\.js$/.test(r.url()))moduleUrl=r.url()});await ready(p);
 const cdp=await c.newCDPSession(p),handle="document.querySelector('[data-folio-drag]')";
 const checklistBefore=await eventCounts(cdp,"document.querySelector('[data-v3-reading-points] input')");assert.equal(checklistBefore.change,1);
 const rounds=[];
 for(let i=0;i<3;i++){
  const before=await eventCounts(cdp,handle);assert.equal(before.pointerdown,1);assert.equal(before.click,1);
  assert.equal(await p.evaluate(()=>window.__folioObserved()),1);
  const state=await p.locator('[data-v7-folio]').evaluate(el=>{const c=el.clinicalFolioController;c.destroy();return c.snapshot()});const after=await eventCounts(cdp,handle);assert.equal(after.pointerdown||0,0);assert.equal(after.click||0,0);assert.equal(state.ownedTweens,0);assert.equal(state.observers,0);assert.equal(await p.evaluate(()=>window.__folioObserved()),0);
  await p.evaluate(async url=>{const m=await import(url),mount=m.mountClinicalFolio||Object.values(m).find(v=>typeof v==='function'),host=document.querySelector('[data-v7-folio]'),root=host.closest('[data-v4]');const a=mount(host,root,()=>!root.classList.contains('is-paused')&&!matchMedia('(prefers-reduced-motion:reduce)').matches);if(mount(host,root,()=>true)!==a)throw Error('Duplicate owner')},moduleUrl);
  assert.deepEqual(await eventCounts(cdp,handle),before);assert.deepEqual(await eventCounts(cdp,"document.querySelector('[data-v3-reading-points] input')"),checklistBefore);rounds.push({before,after,state});
 }
 await p.locator('[data-folio-drag]').evaluate(el=>el.addEventListener('pointerdown',event=>window.__folioPointer=event.pointerId,{once:true}));
 const r=await p.locator('[data-folio-drag]').boundingBox();await p.mouse.move(r.x+r.width/2,r.y+r.height/2);await p.mouse.down();await p.mouse.move(r.x-80,r.y+r.height/2);
 await p.locator('[data-v7-folio]').evaluate(el=>el.clinicalFolioController.destroy());assert.equal(await p.locator('[data-folio-drag]').evaluate(el=>el.hasPointerCapture(window.__folioPointer)),false);await p.mouse.up();
 report.lifecycle=rounds;report.captureReleasedOnDestroy=true;await c.close();report.journeys.push('Three actual CDP listener/native-observer destroy/remount cycles remove owned handlers, observers and tweens; the original checklist keeps one change listener. Destruction during a real drag releases pointer capture.');
}
async function corrections(browser){
 report.poses=[];report.themes=[];report.guideAudit=[];
 for(const width of [1440,768,390,320]){
  const c=await session(browser,{viewport:{width,height:900}}),p=await c.newPage();watch(p,'poses-'+width);await ready(p);
  await p.waitForFunction(()=>document.querySelector('[data-v7-folio]').clinicalFolioController.snapshot().engineLoaded);
  // Viewport screenshots do not resize the viewport and cancel a real captured drag.
  const tab=p.locator('[data-folio-drag]'),r=await tab.boundingBox(),x=r.x+r.width/2,y=r.y+r.height/2;
  await p.mouse.move(x,y);await p.mouse.down();
  for(const dx of [0,-70,-140,-210,-300]){
   await p.mouse.move(x+dx,y,{steps:10});await p.waitForTimeout(90);
   const data=await p.locator('[data-v7-folio]').evaluate(el=>{const rect=s=>el.querySelector(s).getBoundingClientRect().toJSON();return {state:el.clinicalFolioController.snapshot(),jacket:rect('[data-folio-jacket]'),handle:rect('[data-folio-drag]'),paper:rect('.v7-paper-inside'),stage:rect('.v7-paper-stage'),attached:el.querySelector('[data-folio-drag]').parentElement===el.querySelector('[data-folio-jacket]'),overflow:document.documentElement.scrollWidth-innerWidth}});
   assert(data.state.bookDragging,'The native pointer is still captured at every pose');assert(data.attached);assert.equal(data.overflow,0);
   assert(data.jacket.height/data.paper.height<1.14,'Perspective stays close to the paper stack');
   assert(data.jacket.top>=data.stage.top-1&&data.jacket.bottom<=data.stage.bottom+1,'Cover clears both stage edges and controls');
   assert(data.jacket.left>=data.stage.left-1&&data.jacket.right<=data.stage.right+1,'The rear cover stays inside the spread');
   const cx=data.handle.x+data.handle.width/2;
   assert(Math.min(Math.abs(cx-data.jacket.left),Math.abs(cx-data.jacket.right))<35,'Handle follows a physical jacket edge');
   await shot(p,`pose-${width}-${Math.abs(dx)}`);
   await p.screenshot({path:path.join(out,'after',`pose-material-${width}-${Math.abs(dx)}.png`),clip:await p.locator('.v7-jacket-well').boundingBox()});
   report.poses.push({width,dx,...data});
  }
  assert(report.poses.filter(r=>r.width===width).at(-1).state.progress>.8);
  await p.mouse.up();await p.waitForTimeout(500);assert.equal((await stats(p)).bookTarget,1);await shot(p,`open-${width}`);
  await c.close();
 }
 const content=JSON.parse(await fs.readFile(path.join(out,'source-and-bundle-audit.json'),'utf8'));
 const c=await session(browser,{viewport:{width:1440,height:1000}}),p=await c.newPage();watch(p,'37-guides');
 for(const guide of content.routes.filter(r=>r.folio)){
  await p.goto(origin+guide.path);await p.waitForFunction(()=>document.querySelector('[data-v7-folio]')?.clinicalFolioController);
  const data=await p.locator('[data-v7-folio]').evaluate(el=>{const intro=document.querySelector('.v4-reading-cover .st-lede')?.textContent.trim(),text=document.querySelector('.v4-reading-cover').textContent+el.textContent;return {theme:el.dataset.folioTheme,cloth:getComputedStyle(el).getPropertyValue('--folio-cloth').trim(),mark:el.querySelector('.v7-monograph-mark').textContent,h1:document.querySelectorAll('h1').length,introCopies:intro?text.split(intro).length-1:0,checklists:document.querySelectorAll('[data-v3-reading-points]').length,checkboxes:el.querySelectorAll('input[type=checkbox]').length,collapsible:el.querySelectorAll('details,summary').length,oldTitleAndIntro:el.querySelectorAll('.v7-folio-source,.v7-folio-intro').length,contentsOpen:document.querySelector('#reading-contents > details').open,chapterStrips:document.querySelectorAll('.v5-chapter-strip').length,overflow:document.documentElement.scrollWidth-innerWidth}});
  assert.equal(data.theme,guide.theme);assert.equal(data.h1,1);assert(data.introCopies<=1);assert.equal(data.checklists,1);assert(data.checkboxes>0);assert.equal(data.collapsible,0);assert.equal(data.oldTitleAndIntro,0);assert.equal(data.contentsOpen,false);assert.equal(data.chapterStrips,0);assert.equal(data.overflow,0);report.guideAudit.push({path:guide.path,...data});
  if(!report.themes.some(r=>r.theme===data.theme)){
   await place(p);await p.locator('[data-v7-folio]').screenshot({path:path.join(out,'after',`theme-${data.theme}.png`)});
   await p.locator('.v7-jacket-well').screenshot({path:path.join(out,'after',`theme-${data.theme}-material.png`)});
   const issues=await audit(p);assert.equal(issues.length,0);report.themes.push({path:guide.path,...data,axe:issues});
  }
  await p.setViewportSize({width:320,height:900});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(45);
  const fit=await p.locator('[data-v7-folio]').evaluate(el=>{const source=el.querySelector('.v7-jacket-front h3'),title=source.getBoundingClientRect(),mark=el.querySelector('.v7-monograph-mark').getBoundingClientRect(),paper=el.querySelector('.v7-paper-inside').getBoundingClientRect(),last=el.querySelector('.v7-paper-confirmation').getBoundingClientRect();return {titleBottom:title.bottom,markTop:mark.top,policyBottom:last.bottom,paperBottom:paper.bottom,wordOverflow:source.scrollWidth>source.clientWidth+1,overflow:document.documentElement.scrollWidth-innerWidth}});
  assert.equal(fit.wordOverflow,false,'Source words fit without arbitrary mid-word breaks');assert(fit.titleBottom<=fit.markTop+1,'Long source titles clear the monograph stamp on phones');assert(fit.policyBottom<fit.paperBottom-5,'Published preparation content fits the paper');assert.equal(fit.overflow,0);report.guideAudit.at(-1).mobileFit=fit;
  await p.setViewportSize({width:1440,height:1000});
 }
 assert.equal(report.guideAudit.length,37);assert.equal(report.themes.length,6);assert.equal(new Set(report.themes.map(r=>r.cloth)).size,6);assert.equal(new Set(report.themes.map(r=>r.mark)).size,6);
 await c.close();
 const mobile=await session(browser,{viewport:{width:390,height:844},hasTouch:true}),q=await mobile.newPage();watch(q,'empty-modal-regression');await ready(q);
 await q.locator('[data-v3-reading-points] input').first().check();const url=q.url();await q.locator('[data-folio-sheet-open]').tap();await q.waitForTimeout(350);
 assert.equal(await q.locator('dialog :is(details,summary)').count(),0);
 for(let i=0;i<3;i++){await q.locator('#folio-sheet-title').tap();await q.locator('[data-folio-sheet-drag]').focus();await q.keyboard.press('Space');await q.waitForTimeout(320);assert.equal(await q.locator('dialog input').count(),6);assert.equal(await q.locator('dialog input').first().isChecked(),true);assert.equal(await q.locator('dialog [data-folio-points-content]').isVisible(),true)}
 await shot(q,'empty-modal-regression');await q.keyboard.press('Escape');assert.equal(await q.locator('[data-folio-notes-home] input').first().isChecked(),true);assert.equal(q.url(),url);assert.equal(await q.evaluate(()=>window.__folioStorage.length),0);
 await q.reload();await place(q);assert.equal(await q.locator('[data-v3-reading-points] input').first().isChecked(),false);
 assert.equal(await q.evaluate(()=>localStorage.length+sessionStorage.length),0);await mobile.close();
 const responsive=await session(browser,{viewport:{width:1440,height:900}}),r=await responsive.newPage();watch(r,'presentation-continuity');await ready(r);
 await r.locator('[data-v3-reading-points] input').first().check();await r.setViewportSize({width:390,height:900});await r.locator('[data-folio-sheet-open]').click();assert.equal(await r.locator('dialog input').first().isChecked(),true);await r.locator('dialog input').nth(1).check();await r.locator('[data-folio-sheet-close]').click();await r.waitForFunction(()=>!document.querySelector('[data-folio-sheet]').open);assert.equal(await r.locator('[data-folio-sheet-open]').evaluate(el=>el===document.activeElement),true);
 await r.locator('[data-folio-sheet-open]').click();await r.setViewportSize({width:1440,height:900});await r.waitForFunction(()=>!document.querySelector('[data-folio-sheet]').open);assert.equal(await r.locator('[data-folio-notes-home] input:checked').count(),2);assert.equal(await r.evaluate(()=>document.activeElement.matches('[data-folio-notes-home] input:checked')),true);
 const scroll=await r.evaluate(()=>scrollY);await r.mouse.move(1200,700);await r.mouse.wheel(0,250);await r.waitForTimeout(300);assert(Math.abs(await r.evaluate(()=>scrollY)-scroll)>100,'The underlying page scrolls normally after closing and resizing');await responsive.close();
 report.journeys.push('Twenty native pointer poses keep the handle attached and the whole cover within its spread. All 37 guides have one H1, one introduction, one non-collapsible checklist, collapsed full contents and no competing chapter strip. Six material palettes/monographs pass axe. Repeated modal header taps and Space cannot hide the selected checklist; selections survive sheet travel but do not survive reload or enter storage.');
 report.journeys.push('Two selections survive desktop-to-mobile sheet-to-desktop travel. Close returns focus to the launch button; breakpoint return focuses a selected inline checkbox, and ordinary page scrolling is restored.');
}
async function atlas(browser){
 for(const width of [320,390]){
  const c=await session(browser,{viewport:{width,height:900},hasTouch:true,reducedMotion:'reduce'}),p=await c.newPage();watch(p,'atlas-'+width);await p.goto(origin+'/');
  for(const key of ['acne','pigment','hair','medical','laser','aesthetic']){
   await p.locator(`[data-atlas-choice=${key}]`).tap();await p.locator('#skin-atlas').evaluate(el=>scrollTo(0,el.getBoundingClientRect().top+scrollY-10));
   const result=await p.locator(`[data-atlas-panel=${key}]`).evaluate(el=>{const a=el.querySelector('[data-atlas-mobile-guide] a').getBoundingClientRect(),img=el.querySelector('img').getBoundingClientRect(),figure=el.querySelector('figure').getBoundingClientRect(),dock=document.querySelector('.st-mobile-contact').getBoundingClientRect();return {link:a.toJSON(),image:img.toJSON(),figure:figure.toJSON(),dock:dock.toJSON()}});
   assert(result.link.bottom<=result.image.top&&result.link.bottom<result.dock.top,'First real guide comes before prominent artwork and above dock');assert(result.figure.height>=250&&result.image.height>=185);
   const complete=await p.locator(`[data-atlas-panel=${key}]`).evaluate(el=>{const featured=el.querySelector('[data-atlas-featured]'),guides=[...el.querySelectorAll('.v4-atlas-reading nav [data-atlas-guide]')];return {count:guides.length,hasFeatured:guides.some(a=>a.href===featured.href),namesDistinct:featured.getAttribute('aria-label')!==guides[0].textContent.trim()}});
   assert(complete.count>=2&&complete.hasFeatured&&complete.namesDistinct);
   await shot(p,`atlas-${key}-${width}`);
   await p.locator(`[data-atlas-panel=${key}] .v4-atlas-reading nav a`).last().focus();await p.waitForTimeout(45);const r=await p.evaluate(()=>({bottom:document.activeElement.getBoundingClientRect().bottom,dock:document.querySelector('.st-mobile-contact').getBoundingClientRect().top}));assert(r.bottom<r.dock);
  }await c.close();
 }
 const no=await session(browser,{viewport:{width:320,height:900},javaScriptEnabled:false}),p=await no.newPage();await p.goto(origin+'/');const order=await p.locator('#atlas-acne').evaluate(el=>el.querySelector('[data-atlas-mobile-guide] a').getBoundingClientRect().bottom<=el.querySelector('img').getBoundingClientRect().top);assert(order);await no.close();report.journeys.push('All six mobile Atlas first-guide links precede unchanged prominent art and clear the dock; keyboard targets remain above fixed contacts; no-JS lead ordering holds.');
}
(async()=>{
 await fs.mkdir(path.join(out,'after'),{recursive:true});const b=await chromium.launch({executablePath:process.env.STUDIO_CHROME_PATH});
 try{for(const test of [desktop,mobile,keyboard,reducedAndNoJS,lifecycle,atlas,capture,corrections].filter(t=>!process.env.FOLIO_ONLY||process.env.FOLIO_ONLY===t.name)){try{await test(b)}catch(e){report.failures.push({test:test.name,error:String(e)});console.error(test.name,e.stack)}}assert.equal(report.failures.length,0);assert(report.layouts.every(r=>!r.axe.length&&!r.overflow&&!r.broken));assert.equal(report.console.length,0);assert(!report.network.some(r=>r.status>=400||r.failure));}
 finally{await b.close();await fs.writeFile(path.join(out,'browser-report.json'),JSON.stringify(report,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1});
