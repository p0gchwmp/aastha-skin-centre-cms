/** Evidence from the real loopback CMS. Clinical images are excluded from captures. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const modules = process.env.AASTHA_BROWSER_MODULES || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules';
const { chromium } = require(path.join(modules, 'playwright'));
const { AxeBuilder } = require(path.join(modules, '@axe-core/playwright'));
const origin = 'http://127.0.0.1:8021';
const output = path.resolve(process.env.CARE_REVIEW_OUTPUT || 'audit-artifacts/care-edition-review');
const report = {
  sourceSha: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  trackedDirty: !!execFileSync('git', ['diff', '--name-only'], { encoding: 'utf8' }).trim(),
  sizes: [], axe: [], inputs: [], variants: [], errors: [],
};
const widths = [[1920,1080], [1440,900], [1280,800], [768,1024], [390,844], [375,812], [320,800]];
const states = [
  ['atlas', '#skin-atlas'], ['folio', '#treatment-folio'], ['doctor', '#the-doctor'],
  ['care', '#care-experience'], ['exhibition', '#treatment-exhibition'],
  ['journal', '#skin-notes'], ['clinics', '#our-clinics'], ['close', '.fl-close'],
];
async function ready(page, variant = 'care') {
  await page.goto(origin + '/?prototype=' + variant, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => document.querySelector('[data-flagship]')?.dataset.ready === 'true');
}
async function audit(page, label) {
  const result = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  report.axe.push({ label, violations: result.violations });
  assert.equal(result.violations.length, 0, label);
}
async function jump(page, selector) {
  await page.locator(selector).evaluate(el => el.scrollIntoView({ block: 'start', behavior: 'instant' }));
  await page.waitForTimeout(180);
}
async function sheet(page, name) {
  await page.screenshot({ path: path.join(output, name + '.png') });
}
async function visit(browser, mobile) {
  const name = mobile ? 'mobile' : 'desktop';
  const context = await browser.newContext({
    viewport: mobile ? { width:390, height:844 } : { width:1440, height:900 },
    isMobile: mobile, hasTouch: mobile,
    recordVideo: {
      dir: path.join(output, 'recording-source'),
      size: mobile ? { width:390, height:844 } : { width:1440, height:900 },
    },
  });
  const page = await context.newPage();
  page.on('pageerror', error => report.errors.push(error.message));
  await ready(page);
  await page.waitForTimeout(700);
  assert((await page.locator('[data-motion-toggle]').boundingBox()).height >= 44);
  const menu = page.locator('.ce-navigation');
  await menu.locator('summary').focus();
  await page.keyboard.press('Enter');
  assert(await menu.evaluate(el => el.open));
  await sheet(page, name + '-menu');
  await audit(page, name + '-menu');
  await page.keyboard.press('Escape');
  assert(await menu.locator('summary').evaluate(el => el === document.activeElement));

  await jump(page, '#skin-atlas');
  for (const key of ['hair', 'pigment', 'acne']) {
    await page.locator('[data-concern="' + key + '"]').click();
    assert(await page.locator('[data-concern-panel="' + key + '"]').isVisible());
    await page.waitForTimeout(280);
  }
  await page.locator('[data-concern-panel="acne"] [data-care-return]').click();
  assert(await page.locator('[data-concern="acne"]').evaluate(el => el === document.activeElement));
  await sheet(page, name + '-concern-response');
  await audit(page, name + '-concern-response');
  report.inputs.push({ mode:name, result:'Reversible concern choices, actual guide links, return focus and live result' });

  await jump(page, '#treatment-folio');
  if (mobile) {
    for (let i = 0; i < 3; i++) {
      await page.locator('[data-care-next]').tap();
      await page.waitForTimeout(400);
    }
    assert(await page.locator('[data-care-next]').isDisabled());
    assert((await page.locator('[data-care-status]').innerText()).startsWith('4 of 4'));
    await page.locator('[data-care-prev]').tap();
  } else {
    const top = await page.locator('[data-care-folio]').evaluate(el => el.getBoundingClientRect().top + scrollY);
    for (let i = 0; i <= 18; i++) {
      await page.evaluate(y => scrollTo(0, y), top + i * 26);
      await page.waitForTimeout(35);
      if ([0, 9, 18].includes(i)) await sheet(page, name + '-folio-phase-' + i);
    }
    for (let i = 18; i >= 0; i--) {
      await page.evaluate(y => scrollTo(0, y), top + i * 26);
      await page.waitForTimeout(25);
    }
    await page.locator('[data-care-sheet] a').first().focus();
    assert.equal(await page.locator('[data-care-sheet]').first().evaluate(el => getComputedStyle(el).transform), 'none');
  }
  await sheet(page, name + '-folio-response');
  report.inputs.push({ mode:name, result:mobile ? 'Four-sheet mobile controls with bounds and native horizontal rail' : 'Finite descending sequence, reverse scroll and immediately reachable focused links' });

  for (const [label, selector] of states) {
    await jump(page, selector);
    await sheet(page, name + '-' + label);
  }
  await jump(page, '[data-rail]');
  const rail = page.locator('[data-rail]');
  await page.locator('[data-rail-next]').click();
  await page.waitForTimeout(450);
  assert(await rail.evaluate(el => el.scrollLeft > 0));
  await rail.focus();
  await page.keyboard.press('End');
  await page.waitForTimeout(100);
  assert(await page.locator('[data-rail-next]').isDisabled());
  await page.keyboard.press('Home');
  if (!mobile) {
    const box = await rail.boundingBox();
    await page.mouse.move(box.x + box.width * .65, box.y + 180);
    await page.mouse.down();
    await page.mouse.move(box.x + box.width * .25, box.y + 180, { steps: 22 });
    await page.mouse.up();
    assert(await rail.evaluate(el => el.scrollLeft > 0));
  }
  await sheet(page, name + '-exhibition-response');
  await audit(page, name + '-exhibition-response');
  report.inputs.push({ mode:name, result:'Exhibition buttons, keyboard edges and pointer drag alternatives' });
  await jump(page, '#our-clinics');
  await page.locator('[data-clinic-choice="paloura"]').click();
  assert(await page.locator('[data-clinic-panel="paloura"]').isVisible());
  assert((await page.locator('[data-clinic-panel="paloura"]').innerText()).includes('6:00 PM'));
  await sheet(page, name + '-branch-response');
  await audit(page, name + '-branch-response');

  await page.locator('[data-motion-toggle]').click();
  await page.goto(origin + '/book-appointment/', { waitUntil: 'networkidle' });
  assert.equal(await page.locator('[data-motion-preference] button').getAttribute('aria-pressed'), 'true');
  await page.evaluate(() => { window.careOpened = []; window.open = (...args) => { window.careOpened.push(args); return null; }; });
  await page.locator('[data-appointment-form] button[type=submit]').click();
  assert.equal(await page.evaluate(() => careOpened.length), 0);
  await page.locator('[name=name][aria-invalid="true"]').waitFor();
  await sheet(page, name + '-request-validation');
  await audit(page, name + '-request-validation');
  report.inputs.push({ mode:name, result:'Shared pause across navigation and native request constraints, no submission' });
  const video = page.video();
  await context.close();
  fs.copyFileSync(await video.path(), path.join(output, name + '-care-journey.webm'));
}

async function run() {
  fs.mkdirSync(output, { recursive: true });
  const browser = await chromium.launch();
  try {
    for (const [width, height] of widths) {
      const context = await browser.newContext({ viewport:{width,height}, reducedMotion:'reduce' });
      const page = await context.newPage();
      page.on('pageerror', error => report.errors.push(error.message));
      for (const variant of ['flagship-rich', 'richness', 'care']) {
        await ready(page, variant);
        await sheet(page, variant + '-cover-' + width);
        const bounds = await page.locator('.fl-hero-copy .fl-button').boundingBox();
        const result = await page.evaluate(() => ({
          overflow:document.documentElement.scrollWidth > innerWidth,
          h1:document.querySelectorAll('h1').length,
        }));
        if (variant === 'care') {
          const lines = await page.locator('h1').evaluate(heading => {
            const text = [...heading.childNodes].filter(node => node.nodeType === Node.TEXT_NODE).at(-1);
            const range = document.createRange();
            range.selectNodeContents(text);
            return range.getClientRects().length;
          });
          assert.equal(lines, 1, 'Opening word remains whole at ' + width);
        }
        assert(!result.overflow && result.h1 === 1);
        if (variant === 'care') assert(bounds.y + bounds.height < height, 'Opening request action at ' + width);
        report.sizes.push({ width,height,variant,...result,primaryActionBottom:bounds.y+bounds.height });
      }
      if ([1440,390].includes(width)) {
        await audit(page, 'care-reduced-' + width);
        for (const [label, selector] of states) {
          await jump(page, selector);
          await sheet(page, 'care-static-' + width + '-' + label);
        }
        await page.locator('img').evaluateAll(images => images.forEach(image => { image.loading = 'eager'; }));
        await page.evaluate(() => Promise.allSettled([...document.images].map(image => image.decode())));
        assert.equal(await page.locator('img').evaluateAll(images => images.filter(image => !image.naturalWidth).length), 0);
        await page.evaluate(() => scrollTo(0,0));
        await page.screenshot({ path:path.join(output, 'care-full-' + width + '.png'), fullPage:true });
      }
      await context.close();
    }
    await visit(browser, false);
    await visit(browser, true);
    const context = await browser.newContext({ javaScriptEnabled:false, viewport:{width:390,height:844} });
    const page = await context.newPage();
    await page.goto(origin + '/');
    assert.equal(await page.locator('[data-concern-panel]:visible').count(), 6);
    assert.equal(await page.locator('[data-care-sheet]:visible').count(), 4);
    await sheet(page, 'care-no-js-mobile');
    report.noJavaScript = { concerns:6, folios:4, ordinaryPublishedLinks:true };
    await context.close();
    const preserved = await browser.newPage();
    for (const [variant,marker] of Object.entries({
      richness:'[data-richness]', complete:'.ce', flagship:'[data-flagship]',
      'flagship-rich':'[data-rich]', 'living-skin':'[data-lse-root]', v3:'[data-ssd-dock]',
      v4:'[data-v4-shell]', v5:'[data-v5]', 'v5-1':'[data-v51]', direction1:'.v37-atlas', direction2:'.v37-atelier',
    })) {
      const response = await preserved.goto(origin + '/?prototype=' + variant, { waitUntil:'domcontentloaded' });
      assert.equal(response.status(), 200);
      assert(await preserved.locator(marker).count() > 0);
      assert.equal(await preserved.locator('[data-care-edition]').count(), 0);
      report.variants.push({ variant,status:200,preserved:true });
    }
    assert.equal(report.errors.length, 0);
    report.status = 'passed';
  } finally {
    await browser.close();
  }
}
run().catch(error => {
  report.status = 'failed'; report.failure = error.stack;
  console.error(error); process.exitCode = 1;
}).finally(() => {
  fs.writeFileSync(path.join(output, 'browser-review.json'), JSON.stringify(report,null,2));
});
