/* Focused real-browser regression check. Uses the existing Playwright/axe QA
   dependencies (NODE_PATH may point to an isolated installation on Windows).
   Usage: node tools/check_service_marquee.cjs [base URL] [artifact directory] */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { AxeBuilder } = require('@axe-core/playwright');
const base = process.argv[2] || 'http://127.0.0.1:8001';
const output = process.argv[3] || 'audit-artifacts/marquee-check';
fs.mkdirSync(output, { recursive: true });

function contrast(foreground, background) {
  const luminance = rgb => rgb.match(/[\d.]+/g).slice(0,3).map(Number)
    .map(c => c/255 <= .04045 ? c/255/12.92 : ((c/255+.055)/1.055)**2.4)
    .reduce((sum,c,i) => sum+c*[.2126,.7152,.0722][i],0);
  const values=[luminance(foreground),luminance(background)].sort((a,b)=>b-a);
  return (values[0]+.05)/(values[1]+.05);
}

(async () => {
  const browser = await chromium.launch();
  const results = [];
  try {
    for (const [name, width, height] of [['desktop',1440,1000], ['mobile',390,844]]) {
      const context = await browser.newContext({viewport:{width,height}, hasTouch:name==='mobile'});
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.addInitScript(() => {
        window.marqueeCLS = 0;
        new PerformanceObserver(list => list.getEntries().forEach(e => {
          if (!e.hadRecentInput) window.marqueeCLS += e.value;
        })).observe({type:'layout-shift',buffered:true});
      });
      await page.goto(base, {waitUntil:'networkidle'});
      const cls=await page.evaluate(()=>window.marqueeCLS);
      const band = page.locator('[data-v37-marquee]');
      const track = band.locator('.marquee-track');
      const toggle = band.locator('button');
      assert.equal(await band.count(), 1);
      assert.equal(await band.locator('.marquee-set').count(), 2);
      assert.equal(await band.locator('.marquee-set:not([aria-hidden]) li').count(), 6);
      assert.equal(await band.locator('.marquee-set[aria-hidden="true"][inert]').count(), 1);
      const colors=await band.evaluate(e=>({background:getComputedStyle(e).backgroundColor,text:getComputedStyle(e.querySelector('li')).color,separator:getComputedStyle(e.querySelector('li span')).color}));
      const contrastRatios={text:contrast(colors.text,colors.background),separator:contrast(colors.separator,colors.background)};
      assert(contrastRatios.text>=4.5 && contrastRatios.separator>=3,'Inverse palette contrast failed');
      assert(await band.evaluate(e => e.previousElementSibling.matches('[data-v37-hero]') && e.nextElementSibling.matches('.v37-facts')));
      await band.evaluate(e => window.scrollTo({top:e.offsetTop-innerHeight*.48,behavior:'instant'}));
      await page.mouse.move(1,1);
      await page.waitForTimeout(700);
      const x = () => track.evaluate(e => new DOMMatrixReadOnly(getComputedStyle(e).transform).m41);
      const stable = async () => {
        // CSS pause is committed asynchronously by the compositor. Wait for
        // that pending frame, then verify a genuinely stationary animation.
        await track.evaluate(async e => { await e.getAnimations()[0].ready; });
        assert.equal(await track.evaluate(e=>getComputedStyle(e).animationPlayState),'paused');
        const a=await x();
        await page.waitForTimeout(250);
        assert(Math.abs(await x()-a)<.1,'Paused track moved');
      };
      const a=await x();
      await page.waitForTimeout(500);
      const b=await x();
      assert(b<a-3,'Track did not advance');
      const speed=(a-b)*2;
      assert(speed<70,'Movement too fast');
      for(let i=0;i<6;i++) {
        await band.screenshot({path:path.join(output,`${name}-frame-${i}.png`)});
        await page.waitForTimeout(250);
      }
      const axeMoving=await new AxeBuilder({page}).include('.v37-marquee').analyze();
      assert.deepEqual(axeMoving.violations,[]);
      if(name==='desktop') { await band.hover(); await stable(); await page.mouse.move(1,1); }
      await band.locator('.v37-marquee-window').focus();
      await stable();
      await page.keyboard.press('Tab');
      assert(await toggle.evaluate(e=>e===document.activeElement),'Pause not next keyboard target');
      await page.keyboard.press('Enter');
      assert.equal(await toggle.getAttribute('aria-label'),'Resume service marquee');
      await toggle.evaluate(e=>e.blur());
      await page.mouse.move(1,1);
      await stable();
      const axePaused=await new AxeBuilder({page}).include('.v37-marquee').analyze();
      assert.deepEqual(axePaused.violations,[]);
      if(name==='mobile') await toggle.tap(); else await toggle.click();
      await toggle.evaluate(e=>e.blur());
      await page.mouse.move(1,1);
      await page.waitForTimeout(100);
      const resumed=await x(); await page.waitForTimeout(250);
      assert(await x()<resumed,'Resume failed');
      // Offscreen suspension preserves the current position rather than restarting.
      await page.evaluate(()=>window.scrollTo({top:document.body.scrollHeight,behavior:'instant'}));
      await page.waitForTimeout(300);
      await stable();
      await band.evaluate(e=>window.scrollTo({top:e.offsetTop-innerHeight*.48,behavior:'instant'}));
      await page.waitForTimeout(300);
      // Duplicate geometry must close the loop to within a pixel at the boundary.
      const seam=await track.evaluate(e=>{
        const animation=e.getAnimations()[0]; animation.pause(); animation.currentTime=0;
        const start=e.children[0].getBoundingClientRect().x;
        animation.currentTime=animation.effect.getTiming().duration-1;
        const end=e.children[1].getBoundingClientRect().x;
        animation.play(); return Math.abs(end-start);
      });
      assert(seam<1,'Loop has a geometric jump');
      // A second script evaluation must not create another strip or listener.
      await page.addScriptTag({url:`${base}/assets/js/editorial-v37-home.js`});
      assert.equal(await band.locator('.marquee-set').count(),2);
      await toggle.click();
      assert.equal(await toggle.getAttribute('aria-label'),'Resume service marquee');
      // Reload before auditing the page: unrelated legacy runtimes are not idempotent.
      await page.reload({waitUntil:'networkidle'});
      await page.emulateMedia({reducedMotion:'reduce'});
      await band.scrollIntoViewIfNeeded();
      await page.waitForTimeout(300);
      assert.equal(await track.evaluate(e=>getComputedStyle(e).animationName),'none');
      assert.equal(await toggle.isVisible(),false);
      assert.equal(await band.locator('[aria-hidden="true"].marquee-set').isVisible(),false);
      const fullyVisible=await band.evaluate(e=>{
        const box=e.getBoundingClientRect();
        return [...e.querySelectorAll('.marquee-set:not([aria-hidden]) li')].every(li=>{
          const r=li.getBoundingClientRect(); return r.left>=box.left && r.right<=box.right+1 && r.bottom<=box.bottom;
        });
      });
      assert(fullyVisible,'Reduced motion clips a care area');
      const axeReduced=await new AxeBuilder({page}).include('.v37-marquee').analyze();
      assert.deepEqual(axeReduced.violations,[]);
      const fullAxe=await new AxeBuilder({page}).analyze();
      assert.deepEqual(fullAxe.violations,[]);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert.equal(await page.locator('.v37-progress').count(),1);
      assert(await page.locator('.v37-progress').evaluate(e=>e.getBoundingClientRect().width>0));
      assert.equal(await page.locator('html').getAttribute('data-motion-engine'),'motion-13.4.0');
      assert(cls<.01,'Layout shifted');
      assert.deepEqual(errors,[]);
      results.push({name,speedPxPerSecond:speed,seamDeltaPx:seam,cls,contrastRatios,axe:{moving:axeMoving.violations,paused:axePaused.violations,reduced:axeReduced.violations,full:fullAxe.violations,incomplete:fullAxe.incomplete.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))}});
      await context.close();
    }
    // No external scripts: SSR labels remain scrollable, with no dead control.
    const context=await browser.newContext({viewport:{width:390,height:844}});
    const page=await context.newPage();
    await page.route('**/*.js',route=>route.abort());
    await page.goto(base,{waitUntil:'networkidle'});
    assert.equal(await page.locator('.v37-marquee .marquee-set').count(),1);
    assert.equal(await page.locator('[data-v37-marquee-toggle]').isVisible(),false);
    assert.equal(await page.locator('.v37-marquee-window').evaluate(e=>getComputedStyle(e).overflowX),'auto');
    await context.close();
    fs.writeFileSync(path.join(output,'results.json'),JSON.stringify({results,noExternalScripts:'passed'},null,2));
    console.log(JSON.stringify(results.map(({name,speedPxPerSecond,seamDeltaPx,cls})=>({name,speedPxPerSecond,seamDeltaPx,cls})),null,2));
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
