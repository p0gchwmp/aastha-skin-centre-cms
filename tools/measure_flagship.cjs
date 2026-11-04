/* Repeatable local interaction/network lab; not a field INP measurement. */
const fs=require('node:fs'),path=require('node:path'),{execSync}=require('node:child_process');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const out=path.resolve(process.env.PERFORMANCE_DIR||'audit-artifacts/flagship-review');
(async()=>{
 const browser=await chromium.launch({headless:true});const runs=[];
 for(const mobile of [false,true]){
  const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1440,height:900},isMobile:mobile,hasTouch:mobile});
  const client=await page.context().newCDPSession(page);await client.send('Performance.enable');
  await page.addInitScript(()=>{
   window.lab={longTasks:[],events:[],shifts:[],frames:[],lcp:[]};
   const watch=(type,callback,options={})=>{try{new PerformanceObserver(list=>list.getEntries().forEach(callback)).observe({type,buffered:true,...options});}catch{}};
   watch('longtask',e=>lab.longTasks.push({start:e.startTime,duration:e.duration}));
   watch('event',e=>{if(e.interactionId)lab.events.push({name:e.name,duration:e.duration,interactionId:e.interactionId});},{durationThreshold:16});
   watch('layout-shift',e=>{if(!e.hadRecentInput)lab.shifts.push(e.value)});
   watch('largest-contentful-paint',e=>lab.lcp.push({time:e.startTime,element:e.element?.tagName}));
   let last=0;const frame=time=>{if(last)lab.frames.push(time-last);last=time;requestAnimationFrame(frame)};requestAnimationFrame(frame);
  });
  await page.goto(process.env.PERFORMANCE_URL||'http://127.0.0.1:8011/?prototype=flagship',{waitUntil:'networkidle'});
  await page.waitForFunction(()=>document.querySelector('[data-flagship]')?.dataset.ready==='true');
  await page.waitForTimeout(600);
  const initial=await page.evaluate(()=>performance.getEntriesByType('resource').map(e=>({url:e.name,transferBytes:e.transferSize,encodedBytes:e.encodedBodySize,type:e.initiatorType})));
  const initialHeap=(await client.send('Performance.getMetrics')).metrics.find(m=>m.name==='JSHeapUsedSize')?.value;
  // A timed natural scroll sample includes the marquee, pinned atlas and care scene.
  await page.evaluate(()=>new Promise(resolve=>{const start=performance.now(),height=document.documentElement.scrollHeight-innerHeight;const tick=now=>{const p=Math.min(1,(now-start)/10000);scrollTo(0,p*height);if(p<1)requestAnimationFrame(tick);else resolve()};requestAnimationFrame(tick)}));
  for(const key of ['hair','medical','acne']){await page.locator('[data-concern="'+key+'"]').scrollIntoViewIfNeeded();if(mobile)await page.locator('[data-concern="'+key+'"]').tap();else await page.locator('[data-concern="'+key+'"]').click();await page.waitForTimeout(270);}
  await page.locator('[data-rail-next]').scrollIntoViewIfNeeded();await page.locator('[data-rail-next]').click();await page.waitForTimeout(300);
  const journey=await page.evaluate(()=>({resources:performance.getEntriesByType('resource').map(e=>({url:e.name,transferBytes:e.transferSize,encodedBytes:e.encodedBodySize,type:e.initiatorType})),lab}));
  const heap=(await client.send('Performance.getMetrics')).metrics.find(m=>m.name==='JSHeapUsedSize')?.value;
  const percentile=(values,p)=>{const sorted=[...values].sort((a,b)=>a-b);return sorted[Math.min(sorted.length-1,Math.floor(sorted.length*p))]??null};
  const frames=journey.lab.frames.filter(n=>n<1000);
  runs.push({mode:mobile?'mobile':'desktop',conditions:'Unthrottled headless Chromium on loopback; not field performance',initialResources:initial,journeyResources:journey.resources,initialHeapBytes:initialHeap,journeyHeapBytes:heap,lcpObserved:journey.lab.lcp,cls:journey.lab.shifts.reduce((a,b)=>a+b,0),eventTiming:{note:'Synthetic local Event Timing samples, NOT field INP; absence is not proof of responsiveness',count:journey.lab.events.length,maxDurationMs:Math.max(0,...journey.lab.events.map(e=>e.duration)),events:journey.lab.events},longTasks:journey.lab.longTasks,frameIntervals:{count:frames.length,medianMs:percentile(frames,.5),p95Ms:percentile(frames,.95),over50ms:frames.filter(n=>n>50).length},reactLoaded:journey.resources.some(r=>/chunks\/react-/.test(r.url))});await page.close();
 }
 await browser.close();fs.writeFileSync(path.join(out,'interaction-performance.json'),JSON.stringify({sourceSha:execSync('git rev-parse HEAD',{encoding:'utf8'}).trim(),captured:new Date().toISOString(),runs},null,2));console.log(runs.map(r=>({mode:r.mode,cls:r.cls,longTasks:r.longTasks.length,eventMax:r.eventTiming.maxDurationMs,frames:r.frameIntervals,react:r.reactLoaded})));
})().catch(e=>{console.error(e);process.exit(1)});
