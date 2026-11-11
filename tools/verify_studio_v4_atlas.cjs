const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');
const fs = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const origin = process.env.STUDIO_REVIEW_ORIGIN || 'http://127.0.0.1:8855';
const out = process.argv[2] || 'audit-artifacts/cursor-recovery-atlas';
const keys = ['acne','pigment','hair','medical','laser','aesthetic'];
const report = { origin, sourceSha: process.env.STUDIO_SOURCE_SHA || 'working', captures: [], journeys: [], failures: [], console: [], network: [] };

async function context(browser, options) {
  const ctx = await browser.newContext(options);
  await ctx.addInitScript(()=>{
    window.__atlasLayoutShifts=[];
    new PerformanceObserver(list=>{
      for(const entry of list.getEntries())window.__atlasLayoutShifts.push({value:entry.value,time:entry.startTime,recentInput:entry.hadRecentInput});
    }).observe({type:'layout-shift',buffered:true});
  });
  await ctx.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort());
  return ctx;
}
function monitor(page, scenario) {
  page.on('console', msg => { if (['error','warning'].includes(msg.type())) report.console.push({scenario,type:msg.type(),text:msg.text()}); });
  page.on('pageerror', error => report.console.push({scenario,type:'pageerror',text:error.message}));
  page.on('response', response => report.network.push({scenario,url:response.url(),status:response.status(),type:response.request().resourceType()}));
  page.on('requestfailed', request => report.network.push({scenario,url:request.url(),failure:request.failure()?.errorText,type:request.resourceType()}));
}
const stats = page => page.locator('#skin-atlas').evaluate(el => el.careAtlasController.snapshot());
const flat = page => page.locator('#skin-atlas [data-flip-id]').evaluateAll(nodes => nodes.every(n => !n.style.transform));
const shifts = page => page.evaluate(()=>({entries:window.__atlasLayoutShifts,
  cls:window.__atlasLayoutShifts.filter(x=>!x.recentInput).reduce((sum,x)=>sum+x.value,0),
  includingInput:window.__atlasLayoutShifts.reduce((sum,x)=>sum+x.value,0)}));
async function place(page) {
  await page.locator('#skin-atlas').evaluate(el => scrollTo({top:el.getBoundingClientRect().top + scrollY - 20,behavior:'instant'}));
}
async function finish(page) { await page.waitForTimeout(380); }

async function capture(browser) {
  for (const width of [1440,768,390,320]) {
    const ctx = await context(browser,{viewport:{width,height:900},hasTouch:width<=390,reducedMotion:'reduce'});
    const page = await ctx.newPage(); monitor(page,'capture-'+width);
    await page.goto(origin+'/');
    await page.waitForFunction(()=>!!document.querySelector('#skin-atlas').careAtlasController);
    for (const key of keys) {
      const choice = page.locator(`[data-atlas-choice="${key}"]`);
      if(width<=390) await choice.tap(); else await choice.click();
      await place(page);
      await page.evaluate(()=>document.fonts.ready);
      await page.waitForTimeout(90);
      const scene=page.locator('#skin-atlas'), panel=scene.locator('[data-atlas-panel]:not([hidden])');
      const layout=await panel.evaluate(el=>({
        overflow:Math.max(0,document.documentElement.scrollWidth-innerWidth),
        art:el.querySelector('img').getBoundingClientRect().toJSON(),
        copy:el.querySelector('.v4-atlas-reading').getBoundingClientRect().toJSON(),
        title:el.querySelector('h3').textContent,links:[...el.querySelectorAll('.v4-atlas-reading nav a')].map(a=>({label:a.textContent.trim(),href:a.getAttribute('href')})),
        font:getComputedStyle(el.querySelector('h3')).fontSize,ground:getComputedStyle(el.querySelector('.v4-atlas-reading')).backgroundColor,
        broken:!el.querySelector('img').naturalWidth,
      }));
      const axe=await new AxeBuilder({page}).include('#skin-atlas').withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
      report.captures.push({width,key,...layout,axe:axe.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}))});
      await page.screenshot({path:path.join(out,'after',`${key}-${width}.png`)});
      await scene.screenshot({path:path.join(out,'after',`${key}-${width}-full.png`)});
      assert.equal(await panel.count(),1);
      assert.equal((await stats(page)).starts,0,'Reduced-motion selections never start Flip');
    }
    await ctx.close();
  }
}
async function mouse(browser) {
  const ctx=await context(browser,{viewport:{width:1440,height:900},recordVideo:{dir:path.join(out,'raw-video'),size:{width:1152,height:720}}});
  const page=await ctx.newPage();monitor(page,'mouse');
  await page.goto(origin+'/');await place(page);
  await page.waitForFunction(()=>document.querySelector('#skin-atlas').careAtlasController?.snapshot().engineLoaded);
  await page.locator('[data-atlas-choice=acne]').click();await finish(page);
  await page.evaluate(()=>{
    window.__atlasFrames=[];
    const start=performance.now();
    const sample=()=>{
      const p=document.querySelector('#skin-atlas [data-atlas-panel]:not([hidden])');
      const figure=p.querySelector('figure'),r=figure.getBoundingClientRect();
      window.__atlasFrames.push({time:performance.now()-start,key:p.dataset.atlasPanel,x:r.x,y:r.y,width:r.width,height:r.height,transform:figure.style.transform,active:document.querySelector('#skin-atlas').careAtlasController.snapshot().animationActive});
      if(performance.now()-start<650)requestAnimationFrame(sample);
    };requestAnimationFrame(sample);
  });
  await page.locator('[data-atlas-choice=pigment]').click();
  await page.waitForTimeout(75);
  await page.screenshot({path:path.join(out,'after','flip-in-flight.png')});
  await finish(page);
  report.mouseFrames=await page.evaluate(()=>window.__atlasFrames);
  assert(report.mouseFrames.some(f=>f.active&&f.transform),'Real Flip transforms were sampled');
  assert(new Set(report.mouseFrames.filter(f=>f.key==='pigment').map(f=>Math.round(f.x))).size>=3,'Image frame traverses the spread');
  for(const key of ['hair','medical','laser','aesthetic','acne']){
    await page.locator(`[data-atlas-choice=${key}]`).click();await page.waitForTimeout(540);
  }
  // Retarget during the current transition; older completions must not overwrite the latest state.
  for(const key of ['pigment','hair','laser']){
    await page.locator(`[data-atlas-choice=${key}]`).click();await page.waitForTimeout(35);
  }
  await finish(page);assert.equal((await stats(page)).selected,'laser');
  assert.equal((await stats(page)).ownedTweens,0);assert(await flat(page));
  await page.locator('[data-atlas-choice=acne]').click();await page.waitForTimeout(35);
  await page.locator('[data-st-pause]').evaluate(el=>el.click());
  assert(await flat(page));assert.equal((await stats(page)).ownedTweens,0);
  const pausedStarts=(await stats(page)).starts;
  await page.locator('[data-atlas-choice=pigment]').click();
  assert.equal((await stats(page)).starts,pausedStarts);
  await page.screenshot({path:path.join(out,'after','global-pause.png')});
  await page.locator('[data-st-pause]').evaluate(el=>el.click());
  const first=page.locator('[data-atlas-choice=acne]');await first.focus();
  const beforeKeys=(await stats(page)).starts;
  await first.press('ArrowRight');assert.equal((await stats(page)).selected,'pigment');
  await page.keyboard.press('End');assert.equal((await stats(page)).selected,'aesthetic');
  await page.keyboard.press('Home');assert.equal((await stats(page)).selected,'acne');
  await page.keyboard.press(' ');assert.equal((await stats(page)).starts,beforeKeys);assert(await flat(page));
  await page.locator('[data-atlas-choice=pigment]').click();
  await page.locator('[data-atlas-choice=pigment]').press('Enter');
  assert(await flat(page));assert.equal((await stats(page)).ownedTweens,0);
  await page.locator('[data-atlas-choice=laser]').click();await page.waitForTimeout(35);
  await page.locator('#atlas-laser .v4-atlas-reading nav a').first().focus();
  assert(await flat(page));assert.equal((await stats(page)).ownedTweens,0);
  await page.screenshot({path:path.join(out,'after','keyboard-guide-focus.png')});
  await page.locator('[data-atlas-choice=medical]').click();
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>document.querySelector('#skin-atlas').careAtlasController.snapshot().ownedTweens===0);
  assert(await flat(page));assert.equal((await stats(page)).ownedTweens,0);
  await page.emulateMedia({reducedMotion:'no-preference'});
  report.mouseLayoutShifts=await shifts(page);
  assert(report.mouseLayoutShifts.cls<.1);
  const video=page.video();await ctx.close();await video.saveAs(path.join(out,'atlas-mouse.webm'));
  report.journeys.push('Mouse: six layouts, recorded Flip geometry, interruption, global Pause, instant keyboard selection, stable clinical-link focus and live reduced-motion change.');
}
async function touch(browser) {
  const ctx=await context(browser,{viewport:{width:390,height:900},hasTouch:true,recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}});
  const page=await ctx.newPage();monitor(page,'touch');await page.goto(origin+'/');await place(page);
  await page.waitForFunction(()=>document.querySelector('#skin-atlas').careAtlasController?.snapshot().engineLoaded);
  for(const key of ['pigment','hair','laser','medical']){
    await page.locator(`[data-atlas-choice=${key}]`).tap();await page.waitForTimeout(600);
  }
  assert((await stats(page)).starts>=4);
  await page.locator('#atlas-medical .v4-atlas-reading').scrollIntoViewIfNeeded();
  await page.waitForTimeout(700);
  report.touchLayoutShifts=await shifts(page);
  assert(report.touchLayoutShifts.cls<.1);
  const link=page.locator('#atlas-medical .v4-atlas-reading nav a').first();const destination=await link.getAttribute('href');
  await link.tap();await page.waitForURL(origin+destination);
  await page.goBack();
  await page.waitForFunction(()=>document.querySelector('#skin-atlas')?.careAtlasController);
  assert.equal((await stats(page)).selected,'medical');
  await page.locator('[data-atlas-choice=hair]').tap();await finish(page);
  assert.equal((await stats(page)).selected,'hair');
  const video=page.video();await ctx.close();await video.saveAs(path.join(out,'atlas-touch.webm'));
  report.journeys.push('Touch: actual taps change the frame and reading composition; related published guide opens at its real permalink; browser Back restores the selected specialty and remains interactive.');
}
async function listeners(cdp,expression){
  const object=await cdp.send('Runtime.evaluate',{expression});
  const result=await cdp.send('DOMDebugger.getEventListeners',{objectId:object.result.objectId});
  await cdp.send('Runtime.releaseObject',{objectId:object.result.objectId});
  return result.listeners.reduce((map,entry)=>{map[entry.type]=(map[entry.type]||0)+1;return map;},{});
}
async function lifecycle(browser){
  const ctx=await context(browser,{viewport:{width:1440,height:900}});
  await ctx.addInitScript(()=>{
    const tracked=[];
    for(const key of ['ResizeObserver','IntersectionObserver']){
      const Native=window[key];
      window[key]=class extends Native{
        constructor(fn,options){super(fn,options);this.observed=new Set();tracked.push(this);}
        observe(target,options){this.observed.add(target);return super.observe(target,options);}
        unobserve(target){this.observed.delete(target);return super.unobserve(target);}
        disconnect(){this.observed.clear();return super.disconnect();}
      };
    }
    window.__atlasObserverTargets=()=>tracked.flatMap(o=>[...o.observed]).filter(n=>n.matches('[data-v6-atlas], [data-v6-atlas] .v4-atlas-pages')).length;
  });
  const page=await ctx.newPage();monitor(page,'lifecycle');let moduleUrl;
  page.on('response',r=>{if(/\/studio-v4-atlas-[^/]+\.js$/.test(r.url()))moduleUrl=r.url()});
  await page.goto(origin+'/');await place(page);
  await page.waitForFunction(()=>document.querySelector('#skin-atlas').careAtlasController?.snapshot().engineLoaded);
  const cdp=await ctx.newCDPSession(page),index="document.querySelector('#skin-atlas .v4-atlas-index')";
  const before=await listeners(cdp,index);
  assert.equal(before.click,1);assert.equal(before.keydown,1);assert.equal(before.pointerover,1);
  assert.equal(await page.evaluate(()=>window.__atlasObserverTargets()),2);
  const rounds=[];
  for(let i=0;i<3;i++){
    await page.locator('[data-atlas-choice=pigment]').click();
    const destroyed=await page.locator('#skin-atlas').evaluate(el=>{const c=el.careAtlasController;c.destroy();return c.snapshot()});
    await page.waitForTimeout(350);
    const removed=await listeners(cdp,index);
    assert.equal(removed.click||0,0);assert.equal(removed.keydown||0,0);assert.equal(removed.pointerover||0,0);
    assert.equal(await page.evaluate(()=>window.__atlasObserverTargets()),0);
    assert.equal(destroyed.ownedTweens,0);assert.equal(destroyed.listeners,0);assert.equal(destroyed.observerCount,0);
    assert.equal(await page.locator('#skin-atlas [data-atlas-panel]:visible').count(),6);
    await page.evaluate(async url=>{
      const api=await import(url),mount=api.mountCareAtlas||Object.values(api).find(v=>typeof v==='function');
      const atlas=document.querySelector('#skin-atlas'),root=atlas.closest('[data-v4]');
      const first=mount(atlas,root,()=>!matchMedia('(prefers-reduced-motion: reduce)').matches&&!root.classList.contains('is-paused'));
      const second=mount(atlas,root,()=>true);
      if(first!==second)throw Error('Duplicate controller mounted');
    },moduleUrl);
    const remounted=await listeners(cdp,index);assert.deepEqual(remounted,before);
    assert.equal(await page.evaluate(()=>window.__atlasObserverTargets()),2);
    rounds.push({destroyed,removed,remounted});
  }
  await page.locator('[data-atlas-choice=hair]').click();await finish(page);
  await page.setViewportSize({width:768,height:900});await page.waitForTimeout(120);
  assert(await flat(page));assert.equal((await stats(page)).ownedTweens,0);
  await page.evaluate(()=>window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true})));
  await page.evaluate(()=>window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true})));
  await page.locator('[data-atlas-choice=medical]').click();await finish(page);
  assert.equal((await stats(page)).selected,'medical');
  report.lifecycle={before,rounds,after:(await stats(page)),resizeAndBFCache:'PASS'};
  await ctx.close();
  report.journeys.push('CDP confirms exactly one delegated click/keyboard/pointer handler, removal on destroy, no owned tweens, two disconnected platform observers, and stable three-cycle remount with no duplicate owner. Resize and persisted-page events remain usable.');
}
async function fallback(browser){
  const ctx=await context(browser,{javaScriptEnabled:false,viewport:{width:320,height:900}}),page=await ctx.newPage();
  await page.goto(origin+'/');
  assert.equal(await page.locator('#skin-atlas [data-atlas-panel]:visible').count(),6);
  assert.equal(await page.locator('#skin-atlas .v5-editorial img').count(),6);
  await page.locator('[data-atlas-choice=laser]').click();await page.waitForURL('**/#atlas-laser');
  await page.locator('#atlas-laser').screenshot({path:path.join(out,'after','nojs-laser-320.png')});
  await page.locator('#atlas-laser nav a').first().click();await page.waitForURL('**/laser-hair-reduction/');
  assert.equal(await page.locator('.clinical-results').count(),0);
  await ctx.close();
  const off=await context(browser,{viewport:{width:390,height:900}}),p=await off.newPage();
  const scripts=[];p.on('response',r=>{if(r.request().resourceType()==='script')scripts.push(r.url())});
  await p.goto(origin+'/book-appointment/');await p.waitForTimeout(350);
  assert(!scripts.some(url=>/studio-v4-atlas-|\/Flip-/.test(url)));
  report.offRouteScripts=scripts;await off.close();
  report.journeys.push('No JavaScript: six image-led panels, native specialty hash, real guide link and clinical hold. Booking loads no Atlas or Flip module.');
}
(async()=>{
  await fs.mkdir(path.join(out,'after'),{recursive:true});
  const browser=await chromium.launch({executablePath:process.env.STUDIO_CHROME_PATH});
  try{
    const tests=[mouse,touch,lifecycle,fallback,capture].filter(test=>!process.env.STUDIO_ATLAS_ONLY||process.env.STUDIO_ATLAS_ONLY===test.name);
    for(const test of tests){
      try{await test(browser)}catch(e){report.failures.push({test:test.name,error:String(e)});console.error(test.name,e.stack);}
    }
    if(tests.includes(capture))assert.equal(report.captures.length,24);
    assert(report.captures.every(r=>!r.overflow&&!r.broken&&!r.axe.length));
    assert.equal(report.failures.length,0);
    assert.equal(report.console.filter(x=>['error','pageerror'].includes(x.type)).length,0);
    assert(!report.network.some(r=>r.status>=400||r.failure));
  }finally{await browser.close();await fs.writeFile(path.join(out,'browser-report.json'),JSON.stringify(report,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1});
