const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');

const base = process.env.STUDIO_REVIEW_ORIGIN || 'http://127.0.0.1:8844';
const out = process.argv[2] || 'audit-artifacts/completion-batch-5';
const scenes = { collection: '#treatment-collection', exhibition: '#treatment-exhibition', atlas: '#skin-atlas' };
const routes = { home: '/', concerns: '/conditions/', treatments: '/treatments/',
  guide: '/treatments/fractional-co2-laser/', condition: '/treatments/eczema-atopic-dermatitis-treatment/',
  journal: '/blog/', p02: '/blog/post-acne-dark-marks/', doctor: '/dr-cheena-langer/',
  karan: '/locations/karan-nagar/', paloura: '/locations/paloura/', clinics: '/locations/',
  about: '/about/', contact: '/contact/', booking: '/book-appointment/', search: '/search/?query=acne' };
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];
const report = { base, layouts: [], journeys: [], errors: [], imageTransfers: [] };
async function session(browser, options) {
  const context = await browser.newContext(options);
  await context.route('**/*', route => new URL(route.request().url()).origin === base ? route.continue() : route.abort());
  return context;
}
async function settle(page) {
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(160);
}
async function shot(page, name) {
  await settle(page);
  await page.screenshot({ path: path.join(out, 'after', name + '.png') });
}
async function capture(browser) {
  for (const width of [1440, 768, 390, 320]) {
    const context = await session(browser, { viewport: { width, height: 900 }, reducedMotion: 'reduce', hasTouch: width <= 390 });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const [name, route] of Object.entries(routes)) {
      const response = await page.goto(base + route);
      await settle(page);
      const row = await page.evaluate(() => ({
        overflow: Math.max(0, document.documentElement.scrollWidth - innerWidth),
        headings: document.querySelectorAll('main h1').length,
        broken: [...document.images].filter(img => img.currentSrc && img.complete && !img.naturalWidth).map(img => img.currentSrc),
        candidates: document.querySelectorAll('img[src^="/__cinematic-review/"]').length,
        clinicalGallery: document.querySelectorAll('.clinical-results').length,
      }));
      const audit = [1440, 390].includes(width) ? await new AxeBuilder({ page }).withTags(tags).analyze() : null;
      const axe = audit?.violations.map(item => ({ id: item.id, impact: item.impact, nodes: item.nodes.map(node => node.target) })) || [];
      report.layouts.push({ name, width, status: response.status(), ...row, errors: errors.splice(0), axe });
      await shot(page, name + '-' + width);
      if (name === 'home') {
        assert.equal(await page.locator('.is-cinematic-active').count(), 0, 'Reduced motion has no cinematic sticky stage');
        for (const [scene, selector] of Object.entries(scenes)) {
          await page.locator(selector).evaluate(el => el.scrollIntoView({ block: 'start', behavior: 'instant' }));
          await shot(page, scene + '-' + width);
        }
      }
      if (name === 'guide') {
        await page.locator('.v5-reading-cover > .v5-editorial').scrollIntoViewIfNeeded();
        await shot(page, 'guide-art-' + width);
      }
      if (width === 768 && ['treatments', 'concerns'].includes(name)) {
        assert.equal(await page.locator('[data-v4-category-select]:visible').count(), 1);
        assert.equal(await page.locator('.v4-catalogue-filters:visible').count(), 0);
      }
    }
    await context.close();
  }
}
async function collection(browser) {
  const context = await session(browser, { viewport: { width: 1440, height: 900 }, reducedMotion: 'no-preference',
    recordVideo: { dir: path.join(out, 'raw-video'), size: { width: 1152, height: 720 } } });
  const page = await context.newPage();
  const transfers = new Map();
  page.on('response', async response => {
    if (response.url().includes('/__cinematic-review/')) {
      const body = await response.body().catch(() => null);
      transfers.set(new URL(response.url()).pathname, body?.length || 0);
    }
  });
  await page.goto(base + '/');
  const scene = page.locator('#treatment-collection');
  await scene.locator('[data-folio-spread]').waitFor({ state: 'visible' });
  const geometry = await scene.evaluate(el => {
    const region = el.querySelector('.st-folio-scroll');
    const stage = el.querySelector('.st-folio-stage');
    return { start: region.getBoundingClientRect().top + scrollY, height: region.offsetHeight,
      stage: stage.offsetHeight, sticky: getComputedStyle(stage).position };
  });
  const steps = [];
  for (let distance = -550; distance <= geometry.height + 100; distance += 40) {
    await page.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), geometry.start + distance);
    await page.waitForTimeout(100);
    steps.push(await scene.evaluate((el, distance) => ({ distance, sheets: [...el.querySelectorAll('[data-folio-sheet]')].map(sheet => {
      const a = sheet.querySelector('h3 a'); const r = a.getBoundingClientRect();
      return { title: a.textContent.trim(), transform: sheet.style.transform, x: Math.round(r.left), y: Math.round(r.top),
        hit: r.top >= 100 && r.bottom <= innerHeight && a.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)) };
    }) }), distance));
    if ([-70, 170, 410, 650].includes(distance)) await shot(page, 'motion-' + distance);
  }
  report.collection = { geometry, steps };
  assert.equal(geometry.sticky, 'sticky');
  assert(geometry.height - geometry.stage <= 640.1, 'Short choreography runway');
  assert(steps.some(s => s.distance < 0 && s.sheets.some(c => c.hit)), 'A guide is useful before sticky starts');
  assert(steps.some(s => s.sheets.every(c => c.hit)), 'All six titles become directly clickable');
  assert(steps.some(s => s.sheets.some(c => /rotate/.test(c.transform))), 'Real gathering pose');
  await page.evaluate(y => scrollTo(0, y), geometry.start + 230);
  const button = scene.locator('[data-folio-spread]');
  await button.click();
  assert.equal(await button.getAttribute('aria-pressed'), 'true');
  assert.equal(await scene.locator('[data-folio-sheet]').evaluateAll(items => items.filter(e => e.style.transform).length), 0);
  await shot(page, 'motion-paused');
  await button.click();
  const destination = scene.getByRole('link', { name: 'Laser Hair Reduction', exact: true });
  await destination.focus();
  assert.equal(await scene.locator('[data-folio-sheet]').evaluateAll(items => items.filter(e => e.style.transform).length), 0);
  await shot(page, 'motion-keyboard');
  const globalPause = page.locator('[data-st-pause]');
  await globalPause.click();
  assert.equal(await scene.evaluate(el => el.classList.contains('is-cinematic-active')), false);
  assert.equal(await scene.locator('[data-folio-sheet]').evaluateAll(items => items.filter(e => e.style.transform).length), 0);
  await globalPause.click();
  await destination.focus();
  await destination.press('Enter');
  await page.waitForURL('**/laser-hair-reduction/');
  const video = page.video(); await context.close();
  await video.saveAs(path.join(out, 'collection-cinematic.webm'));
  report.imageTransfers.push({ journey: 'desktop collection through all poses and laser destination', assets: Object.fromEntries(transfers), totalBytes: [...transfers.values()].reduce((a,b) => a+b,0) });
  report.journeys.push('Cinematic descending, gathering and settling; first guide early; all six hit-tested; pause/resume; stable focus; real guide navigation.');
}
async function interactions(browser) {
  const context = await session(browser, { viewport: { width: 390, height: 900 }, hasTouch: true, reducedMotion: 'reduce',
    recordVideo: { dir: path.join(out, 'raw-video'), size: { width: 390, height: 900 } } });
  const page = await context.newPage();
  await page.goto(base + '/');
  const scene = page.locator('#treatment-collection');
  await scene.locator('[data-v5-sheet-next]').tap();
  await page.waitForTimeout(200);
  assert.match(await scene.locator('[data-v5-sheet-status]').innerText(), /2 of 6/);
  await shot(page, 'mobile-collection-next');
  const atlas = page.locator('#skin-atlas');
  await atlas.locator('[data-atlas-choice="laser"]').tap();
  assert.equal(await atlas.locator('#atlas-laser img').count(), 1);
  await shot(page, 'mobile-atlas-laser');
  const exhibition = page.locator('#treatment-exhibition');
  await exhibition.locator('[data-rail-next]').tap();
  await page.waitForTimeout(200);
  await shot(page, 'mobile-exhibition-next');
  assert(await exhibition.locator('.st-rail').evaluate(el => el.scrollLeft > 0));
  await page.goto(base + '/treatments/');
  await page.locator('[data-v4-category-select]').selectOption({ label: 'Pigmentation and laser treatments' });
  assert.equal(await page.locator('[data-v4-directory-group]:visible').count(), 1);
  const disclosure = page.locator('[data-v5-preview-disclosure]');
  assert.equal(await disclosure.getAttribute('open'), null);
  await disclosure.locator('summary').tap();
  await shot(page, 'mobile-directory-open');
  await page.locator('[data-v4-directory-preview] [data-v4-preview-link]').tap();
  await page.waitForURL('**/treatments/**');
  const video = page.video(); await context.close();
  await video.saveAs(path.join(out, 'mobile-discovery.webm'));
  report.journeys.push('Reduced-motion touch sheet rail; atlas image selection; exhibition advance; mobile category and native preview disclosure; guide navigation.');
}
async function fallback(browser) {
  const context = await session(browser, { javaScriptEnabled: false, viewport: { width: 320, height: 900 } });
  const page = await context.newPage();
  await page.goto(base + '/');
  assert.equal(await page.locator('[data-folio-sheet] h3 a:visible').count(), 6);
  assert.equal(await page.locator('[data-atlas-panel]:visible').count(), 6);
  assert.equal(await page.locator('[data-folio-spread]:visible').count(), 0);
  await page.locator('#treatment-collection').evaluate(el => el.scrollIntoView());
  await shot(page, 'nojs-collection-320');
  for (const [route, count] of [['/conditions/', 53], ['/treatments/', 52]]) {
    await page.goto(base + route);
    assert.equal(await page.locator('[data-v4-directory-entry]').count(), count);
    const disclosure = page.locator('[data-v5-preview-disclosure]');
    await disclosure.locator('summary').click();
    assert.equal(await page.locator('[data-v4-directory-preview] img:visible').count(), 1);
  }
  await page.goto(base + '/treatments/acne-scar-treatment/?clinical-results-review=1');
  assert.equal(await page.locator('.clinical-results').count(), 0);
  const asset = await context.request.get(base + '/assets/images/clinical-results/acne-scar-treatment/acne-scar-treatment-01.webp');
  assert.equal(asset.status(), 404);
  assert.equal(asset.headers()['cache-control'], 'no-store');
  await context.close();
  report.journeys.push('No JavaScript: six static image-led sheets, six atlas panels, 53 concern labels / 52 treatment entries, native image disclosure. Clinical galleries and direct result paths remain blocked.');
}
(async () => {
  await fs.mkdir(path.join(out, 'after'), { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME_PATH });
  try {
    for (const journey of [collection, interactions, fallback, capture]) {
      try { await journey(browser); } catch (error) { report.errors.push({ journey: journey.name, error: String(error) }); }
    }
    assert(report.layouts.length === Object.keys(routes).length * 4);
    assert(report.layouts.every(row => row.status === 200 && row.headings === 1 && !row.overflow && !row.broken.length && !row.errors.length && !row.axe.length && !row.clinicalGallery), 'Rendered layout/accessibility failure');
    assert.equal(report.errors.length, 0, 'Journey errors');
  } finally {
    await browser.close();
    await fs.writeFile(path.join(out, 'browser-report.json'), JSON.stringify(report, null, 2));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
