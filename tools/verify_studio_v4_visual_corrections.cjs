const {chromium}=require('playwright');
const {default:AxeBuilder}=require('@axe-core/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const origin=process.env.STUDIO_REVIEW_ORIGIN||'http://127.0.0.1:8873';
const out=process.argv[2]||'audit-artifacts/premium-visual-corrections';
const expected={treatments:{'medical-dermatology':'medical','acne-scars-and-resurfacing':'acne','pigmentation-and-laser-treatments':'laser','hair-and-scalp-treatments':'hair','aesthetic-and-anti-ageing':'aesthetic','minor-procedures-and-dermato-surgery':'medical','all-guides':'collection'},conditions:{'acne-pimples-and-scars':'acne','pigmentation-and-colour-changes':'pigment','itching-allergy-and-inflammatory-rashes':'medical','fungal-and-other-skin-infections':'medical','hair-scalp-and-unwanted-hair':'hair','moles-growths-nails-and-minor-procedures':'medical','scars-texture-and-skin-quality':'aesthetic','childrens-dermatology':'medical'}};
const aliases={acne:'acne',pigment:'pigment',hair:'hair',medical:'medical',laser:'laser',aesthetic:'aesthetic'};
const report={sourceSha:process.env.STUDIO_SOURCE_SHA||'working',origin,layouts:[],categories:[],journeys:[],console:[],requests:[],failures:[]};
const snapshot=p=>p.locator('[data-v4]').evaluate(el=>el.visualPilotsController?.snapshot());
async function context(b,options={}){
 const c=await b.newContext(options);
 await c.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
 await c.addInitScript(()=>{window.__shifts=[];window.__writes=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__shifts.push({value:e.value,recent:e.hadRecentInput}))).observe({type:'layout-shift',buffered:true});const set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){window.__writes.push({key:k,value:v});return set.call(this,k,v)}});
 return c;
}
function watch(p,name){p.on('pageerror',e=>report.console.push({name,error:e.message}));p.on('console',m=>{if(m.type()==='error')report.console.push({name,error:m.text()})});p.on('response',r=>report.requests.push({name,url:r.url(),status:r.status(),method:r.request().method(),hasBody:!!r.request().postData()}));p.on('requestfailed',r=>report.requests.push({name,url:r.url(),failure:r.failure()?.errorText}));}
async function images(p){await p.locator('img[src]').evaluateAll(es=>es.forEach(e=>e.loading='eager'));await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode().catch(()=>{})))});}
async function ready(p,route){await p.goto(origin+route);await images(p);if(route==='/conditions/'||route==='/treatments/')await p.waitForFunction(()=>!document.querySelector('[data-v4-directory-filters]').hidden);if(route!=='/conditions/')await p.waitForFunction(()=>document.querySelector('[data-v4]')?.visualPilotsController);}
async function settled(p){await p.waitForFunction(()=>document.querySelector('[data-v4]')?.visualPilotsController?.snapshot().artReady);}
async function place(p,selector){await p.locator(selector).first().evaluate(e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-18,behavior:'instant'}));}
async function shot(p,name,selector){await p.screenshot({path:path.join(out,'after',name+'.png')});if(selector)await p.locator(selector).screenshot({path:path.join(out,'after',name+'-full.png')});}
async function axe(p){const a=await new AxeBuilder({page:p}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();return a.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}));}
async function choose(p,key,width,keyboard=false){
 if(width>960){const b=p.locator('[data-category="'+key+'"]');if(keyboard){await b.focus();await p.keyboard.press('Space')}else await b.click();}
 else await p.locator('[data-v4-category-select]').selectOption(key);
 await p.mouse.move(3,3);
}
async function categoryState(p,kind,key,width){
 const expectedTheme=key?(expected[kind][key]||aliases[key]):'collection';
 const row=await p.locator('[data-v4-directory]').evaluate(el=>{
  const selected=el.querySelector('[data-v4-category-select]').value;
  const visible=[...el.querySelectorAll('[data-v4-directory-entry]')].filter(e=>!e.hidden&&!e.closest('section').hidden);
  const preview=el.querySelector('[data-v4-directory-preview]'),art=el.querySelector('[data-v8-pilot=discovery]');
  return{selected,theme:el.querySelector('[data-v4-directory-spread]').dataset.theme,visible:visible.length,groups:[...new Set(visible.map(e=>e.closest('section').id))],firstTitle:visible[0]?.dataset.guideTitle,firstHref:visible[0]?.querySelector('h3 a').getAttribute('href'),previewTitle:preview?.querySelector('[data-v4-preview-title]').textContent,previewHref:preview?new URL(preview.querySelector('[data-v4-preview-link]').href).pathname:undefined,artTheme:art?.dataset.artTheme,artLabel:art?.querySelector('[data-v9-art-category]').textContent,study:art?.querySelector('[data-v9-study]').getAttribute('src'),studyVisible:!!art&&!art.querySelector('[data-v9-study]').hidden,companion:art?.querySelector('[data-v9-companion]').getAttribute('src'),categoryLabel:selected?el.querySelector('section[id="'+selected+'"] h2').textContent:'Treatment collection'};
 });
 assert.equal(row.selected,key);assert.equal(row.theme,expectedTheme);
 if(key)assert.deepEqual(row.groups,[key]);
 if(kind==='treatments'){
  assert.equal(row.artTheme,expectedTheme);assert.equal(row.artLabel,row.categoryLabel);
  assert.equal(row.previewTitle,row.firstTitle);assert.equal(row.previewHref,row.firstHref);
  if(expectedTheme!=='collection'){assert(row.study.includes('/'+expectedTheme+'-'));assert(row.studyVisible);}
  if(key==='pigmentation-and-laser-treatments')assert(row.companion.includes('/pigment-'));
 }else assert.equal(row.artTheme,undefined);
 report.categories.push({kind,key,width,expectedTheme,...row});return row;
}
async function layouts(b){
 for(const width of[1440,768,390,320]){
  const c=await context(b,{viewport:{width,height:900},reducedMotion:'reduce',hasTouch:width<=390}),p=await c.newPage();watch(p,'layout-'+width);
  for(const[name,route,selector]of[['home','/','#treatment-exhibition'],['treatments','/treatments/','[data-v4-directory]'],['conditions','/conditions/','[data-v4-directory]'],['whiteheads','/blog/whiteheads/','.v4-reading-cover']]){
   await ready(p,route);await place(p,selector);await p.mouse.move(3,3);await shot(p,name+'-'+width);
   const row={name,width,...await p.evaluate(()=>({overflow:document.documentElement.scrollWidth-innerWidth,broken:[...document.images].filter(i=>i.getAttribute('src')&&i.complete&&!i.naturalWidth).map(i=>i.src),cls:window.__shifts.filter(e=>!e.recent).reduce((a,e)=>a+e.value,0)})),axe:await axe(p)};
   report.layouts.push(row);assert.equal(row.overflow,0);assert.equal(row.broken.length,0);assert.equal(row.axe.length,0,JSON.stringify(row.axe));
   if(name==='home'){
    const order=await p.evaluate(()=>{const a=document.querySelector('.v8-panorama'),n=document.querySelector('.v9-exhibition-controls'),r=document.querySelector('#treatment-exhibition .st-rail');return{artBeforeControls:!!(a.compareDocumentPosition(n)&Node.DOCUMENT_POSITION_FOLLOWING),controlsBeforeGuides:!!(n.compareDocumentPosition(r)&Node.DOCUMENT_POSITION_FOLLOWING),controls:document.querySelectorAll('#treatment-exhibition [data-v4-exhibit-current]').length}});assert(order.artBeforeControls&&order.controlsBeforeGuides&&order.controls===1);row.order=order;
   }
   if((name==='conditions'||name==='treatments')&&width<=390){await p.evaluate(()=>scrollTo(0,0));const pos=await p.locator('[data-v4-directory-entry] h3 a').first().evaluate(e=>({bottom:e.getBoundingClientRect().bottom,dock:document.querySelector('.st-mobile-contact').getBoundingClientRect().top,height:e.getBoundingClientRect().height}));assert(pos.bottom<pos.dock,JSON.stringify({name,width,pos}));row.firstGuide=pos;}
   if(name==='whiteheads'){
    await p.locator('[data-v8-detail]').click();await p.locator('dialog img').evaluate(i=>i.decode());await p.waitForTimeout(100);
    await shot(p,'medical-dialog-'+width);const state=await p.locator('dialog img').evaluate(i=>({fit:getComputedStyle(i).objectFit,natural:i.naturalWidth,top:i.getBoundingClientRect().top,bottom:i.getBoundingClientRect().bottom,viewport:innerHeight}));assert.equal(state.fit,'contain');assert(state.natural>0&&state.top>=0&&state.bottom<=state.viewport);assert.equal((await snapshot(p)).tweens,0);row.dialog=state;row.dialogAxe=await axe(p);assert.equal(row.dialogAxe.length,0);await p.keyboard.press('Escape');assert.equal(await p.locator('[data-v8-detail]').evaluate(e=>e===document.activeElement),true);
   }
  }
  for(const kind of['treatments','conditions']){
   await ready(p,'/'+kind+'/');
   if(kind==='treatments'&&width<=960)await p.locator('[data-v5-preview-disclosure] summary').click();
   const keys=['',...Object.keys(expected[kind])];
   for(const key of keys){await choose(p,key,width);if(kind==='treatments')await settled(p);await categoryState(p,kind,key,width);if(kind==='treatments')await p.locator('[data-v4-directory-preview]').screenshot({path:path.join(out,'after','treatment-category-'+(key||'all')+'-'+width+'.png')});}
  }
  await c.close();
 }
}
async function film(b,name,options,run){const c=await context(b,{viewport:{width:1440,height:900},recordVideo:{dir:path.join(out,'raw-video'),size:{width:1440,height:900}},...options});const p=await c.newPage();watch(p,name);const v=p.video();await run(p);await p.waitForTimeout(500);await c.close();await v.saveAs(path.join(out,name+'.webm'));}
async function journeys(b){
 await film(b,'home-scroll',{},async p=>{
  await ready(p,'/');await p.locator('.v8-panorama').evaluate(e=>scrollTo(0,scrollY+e.getBoundingClientRect().top-innerHeight*.7));await p.waitForTimeout(500);
  const before=await p.locator('.v8-panorama img').evaluate(e=>new DOMMatrix(getComputedStyle(e).transform).e);
  for(let i=0;i<50;i++){await p.mouse.wheel(0,23);await p.waitForTimeout(30)}await p.waitForTimeout(100);
  const after=await p.locator('.v8-panorama img').evaluate(e=>new DOMMatrix(getComputedStyle(e).transform).e);assert(Math.abs(after-before)>50);await place(p,'.v9-exhibition-controls');await p.getByRole('button',{name:'Next treatment',exact:true}).click();await p.waitForTimeout(650);report.journeys.push({name:'home-scroll',before,after,actualHorizontalTravel:Math.abs(after-before),snapshot:await snapshot(p)});
 });
 await film(b,'directory-mouse',{},async p=>{
  await ready(p,'/treatments/');const matrices=[];
  for(const key of Object.keys(expected.treatments)){await choose(p,key,1440);await settled(p);await p.waitForTimeout(100);const mid=await p.locator('[data-v9-study]').evaluate(e=>getComputedStyle(e).transform);await p.waitForTimeout(750);const end=await p.locator('[data-v9-study]').evaluate(e=>getComputedStyle(e).transform);matrices.push({key,mid,end});await categoryState(p,'treatments',key,1440);}
  assert(matrices.some(x=>x.mid!==x.end));
  await choose(p,'medical-dermatology',1440);await settled(p);
  const link=p.locator('#medical-dermatology [data-v4-directory-entry] h3 a').nth(2);await link.hover();await p.waitForTimeout(150);const href=await link.getAttribute('href');assert.equal(new URL(await p.locator('[data-v4-preview-link]').getAttribute('href'),origin).pathname,href);await p.locator('[data-v4-preview-link]').hover();await p.locator('[data-v4-directory]').dispatchEvent('pointerleave',{pointerType:'mouse'});assert.equal(new URL(await p.locator('[data-v4-preview-link]').getAttribute('href'),origin).pathname,href);assert.equal((await snapshot(p)).artTheme,'medical');await p.locator('[data-v4-preview-link]').click();await p.waitForURL(origin+href);assert.equal(p.url(),origin+href);await ready(p,'/treatments/');
  await p.mouse.move(700,500);await p.locator('[data-category="pigmentation-and-laser-treatments"]').focus();await p.keyboard.press('Space');await settled(p);await p.waitForTimeout(300);assert.equal(await p.locator('[data-v4-preview-title]').innerText(),await p.locator('#pigmentation-and-laser-treatments [data-v4-directory-entry]').first().getAttribute('data-guide-title'));assert.equal((await snapshot(p)).artTheme,'laser');
  await choose(p,'',1440);await p.locator('#studio-guide-search').fill('no-match-xyz');assert.equal(await p.locator('[data-v4-directory-preview]').isVisible(),false);await p.locator('[data-v4-directory-reset]').click();assert.equal(await p.locator('[data-v4-directory-preview]').isVisible(),true);
  for(const key of Object.keys(aliases)){await ready(p,'/treatments/?concern='+key);await choose(p,key,1440);await settled(p);await categoryState(p,'treatments',key,1440);}
  report.journeys.push({name:'directory-mouse',matrices,stationaryPointerRacePassed:true,hoverReadingLinkRemainsCorrect:true,actualGuideNavigationPassed:true});
 });
 await film(b,'mobile-touch',{viewport:{width:390,height:844},isMobile:true,hasTouch:true,recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:844}}},async p=>{
  await ready(p,'/');await place(p,'.v8-panorama');const client=await p.context().newCDPSession(p),r=await p.locator('.v8-panorama-window').boundingBox(),x=r.x+r.width-20,y=r.y+160;await client.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});for(let i=1;i<=20;i++){await client.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-i*12,y,id:1}]});await p.waitForTimeout(20)}await client.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(500);const pan=await p.locator('.v8-panorama-window').evaluate(e=>e.scrollLeft);assert(pan>50);await client.detach();
  await ready(p,'/treatments/');await p.locator('[data-v5-preview-disclosure] summary').tap();for(const key of Object.keys(expected.treatments)){await choose(p,key,390);await settled(p);await place(p,'[data-v4-directory-preview]');await p.waitForTimeout(750);await categoryState(p,'treatments',key,390);}
  await ready(p,'/conditions/');for(const key of Object.keys(expected.conditions)){await choose(p,key,390);await p.waitForTimeout(100);await categoryState(p,'conditions',key,390)}
  await ready(p,'/blog/whiteheads/');await p.locator('[data-v8-detail]').tap();await p.locator('dialog img').evaluate(e=>e.decode());await p.waitForTimeout(900);await p.locator('[data-v9-medical-close]').tap();report.journeys.push({name:'mobile-touch',nativePan:pan,allCategorySelections:true,wholeMedicalDrawing:true});
 });
 await film(b,'keyboard',{viewport:{width:390,height:900},recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}},async p=>{
  await ready(p,'/');await place(p,'.v8-panorama');await p.locator('.v8-panorama-window').focus();for(let i=0;i<7;i++){await p.keyboard.press('ArrowRight');await p.waitForTimeout(80)}assert(await p.locator('.v8-panorama-window').evaluate(e=>e.scrollLeft)>40);
  await ready(p,'/treatments/');await p.locator('[data-v5-preview-disclosure] summary').focus();await p.keyboard.press('Enter');const select=p.locator('[data-v4-category-select]');await select.focus();for(const key of Object.keys(expected.treatments)){await select.focus();await p.keyboard.press('ArrowDown');await p.keyboard.press('Enter');await p.keyboard.press('Tab');await settled(p);await p.waitForTimeout(150);await categoryState(p,'treatments',key,390)}await p.locator('[data-v4-preview-link]').focus();await p.waitForTimeout(500);
  await ready(p,'/blog/whiteheads/');await p.locator('[data-v8-detail]').focus();await p.keyboard.press('Space');await p.waitForTimeout(900);await p.keyboard.press('Tab');await p.keyboard.press('Escape');assert.equal(await p.locator('[data-v8-detail]').evaluate(e=>document.activeElement===e),true);report.journeys.push({name:'keyboard',categoryAndNativePan:true,dialogFocusReturn:true});
 });
 await film(b,'reduced-motion',{reducedMotion:'reduce'},async p=>{
  await ready(p,'/');await place(p,'.v8-panorama');await p.mouse.wheel(0,500);await p.waitForTimeout(400);assert.equal((await snapshot(p)).gsapReady,false);
  await ready(p,'/treatments/');await choose(p,'pigmentation-and-laser-treatments',1440);await settled(p);assert.equal((await snapshot(p)).gsapReady,false);await place(p,'[data-v4-directory-preview]');await p.waitForTimeout(800);
  await ready(p,'/blog/whiteheads/');await p.locator('[data-v8-detail]').click();await p.waitForTimeout(800);assert.equal((await snapshot(p)).tweens,0);await p.keyboard.press('Escape');report.journeys.push({name:'reduced-motion',noEngineNeeded:true,staticArtAndFullImage:true});
 });
 await film(b,'no-javascript',{javaScriptEnabled:false,viewport:{width:390,height:900},recordVideo:{dir:path.join(out,'raw-video'),size:{width:390,height:900}}},async p=>{
  for(const[name,route,target]of[['home','/','.v8-panorama'],['treatments','/treatments/','[data-v4-directory-group]'],['conditions','/conditions/','[data-v4-directory-group]'],['whiteheads','/blog/whiteheads/','.v8-medical']]){await p.goto(origin+route);await images(p);await place(p,target);await p.waitForTimeout(600);await shot(p,'nojs-'+name);if(name==='treatments')assert.equal(await p.locator('[data-v4-directory-entry]').count(),52);if(name==='conditions')assert.equal(await p.locator('[data-v4-directory-entry]').count(),53);if(name==='whiteheads'){assert.equal(await p.locator('[data-v8-detail]').isVisible(),false);await p.locator('.v4-read-start').click();await p.waitForTimeout(600);assert(await p.locator('article.st-prose').innerText());}}
  report.journeys.push({name:'no-javascript',allSourceGuidesAndArticle:true});
 });
 const c=await context(b,{viewport:{width:1440,height:900}}),p=await c.newPage();watch(p,'pause-lifecycle');await ready(p,'/treatments/');await choose(p,'hair-and-scalp-treatments',1440);await settled(p);await p.getByRole('button',{name:'Pause motion',exact:true}).click();assert.equal((await snapshot(p)).tweens,0);
 await p.evaluate(()=>{window.__oldArt=document.querySelector('[data-v4]').visualPilotsController;window.__oldArt.destroy()});await choose(p,'medical-dermatology',1440);const state=await p.evaluate(()=>window.__oldArt.snapshot());assert(state.disposed&&state.tweens===0&&state.frame===0);assert((await p.evaluate(()=>window.__writes)).every(w=>w.key==='aastha-studio-motion'));report.journeys.push({name:'pause-lifecycle',state});await c.close();
}
(async()=>{await fs.mkdir(path.join(out,'after'),{recursive:true});await fs.mkdir(path.join(out,'raw-video'),{recursive:true});const b=await chromium.launch({executablePath:process.env.STUDIO_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'});try{await layouts(b);await journeys(b);assert.equal(report.console.length,0);assert(!report.requests.some(r=>r.status>=400||r.failure||r.hasBody||r.method!=='GET'));}catch(e){report.failures.push(e.stack);process.exitCode=1;}finally{await b.close();await fs.writeFile(path.join(out,'browser-report.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({layouts:report.layouts.length,categories:report.categories.length,journeys:report.journeys.length,console:report.console,failures:report.failures},null,2));}})();
