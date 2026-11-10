const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');

const base = process.env.STUDIO_REVIEW_ORIGIN || 'http://127.0.0.1:8833';
const out = process.argv[2] || 'audit-artifacts/completion-batch-4';
const routes = {
  home: '/', concerns: '/conditions/', treatments: '/treatments/',
  condition: '/treatments/eczema-atopic-dermatitis-treatment/', laser: '/treatments/fractional-co2-laser/',
  lhr: '/treatments/laser-hair-reduction/', article: '/blog/post-acne-dark-marks/', journal: '/blog/',
  about: '/about/', doctor: '/dr-cheena-langer/', karan: '/locations/karan-nagar/',
  paloura: '/locations/paloura/', clinics: '/locations/', contact: '/contact/', booking: '/book-appointment/',
  search: '/search/?query=laser', peels: '/treatments/chemical-peels/',
};
const scenes = { collection: '#treatment-collection', atlas: '#skin-atlas', exhibition: '#treatment-exhibition', footer: '.st-footer' };
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];

async function session(browser, options) {
  const context = await browser.newContext(options);
  await context.route('**/*', route => new URL(route.request().url()).origin === base ? route.continue() : route.abort());
  return context;
}

async function capture(browser, report) {
  for (const width of [1440, 768, 390, 320]) {
    const context = await session(browser, { viewport: { width, height: 900 }, reducedMotion: 'reduce', hasTouch: width <= 390 });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const [name, route] of Object.entries(routes)) {
      const response = await page.goto(base + route);
      const row = await page.evaluate(() => ({
        overflow: Math.max(0, document.documentElement.scrollWidth - innerWidth),
        headings: document.querySelectorAll('main h1').length,
        broken: [...document.images].filter(img => img.currentSrc && img.complete && !img.naturalWidth).length,
        photoWidth: document.querySelector('main .v4-portrait')?.getBoundingClientRect().width || 0,
        photoRadius: document.querySelector('main .v4-portrait') && getComputedStyle(document.querySelector('main .v4-portrait')).borderRadius,
        branchPanel: document.querySelector('.v4-branch-hours') && getComputedStyle(document.querySelector('.v4-branch-hours')).backgroundColor,
        ground: getComputedStyle(document.querySelector('[data-v4]')).backgroundColor,
        footerText: parseFloat(getComputedStyle(document.querySelector('.st-footer nav a')).fontSize),
      }));
      const audit = [1440, 390].includes(width) ? await new AxeBuilder({ page }).withTags(tags).analyze() : null;
      const axe = audit?.violations.map(item => ({ id: item.id, nodes: item.nodes.map(node => node.target) })) || [];
      report.layouts.push({ name, width, status: response.status(), ...row, errors: errors.splice(0), axe });
      await page.screenshot({ path: path.join(out, 'after', name + '-' + width + '.png') });
      if (name === 'home') {
        for (const [scene, selector] of Object.entries(scenes)) {
          await page.locator(selector).evaluate(el => el.scrollIntoView({ block: 'start', behavior: 'instant' }));
          await page.screenshot({ path: path.join(out, 'after', scene + '-' + width + '.png') });
        }
      }
    }
    await context.close();
  }
}

async function collection(browser, report) {
  const context = await session(browser, {
    viewport: { width: 1440, height: 900 }, reducedMotion: 'no-preference',
    recordVideo: { dir: path.join(out, 'raw-video'), size: { width: 1152, height: 720 } },
  });
  const page = await context.newPage();
  await page.goto(base + '/');
  const scene = page.locator('#treatment-collection');
  const button = scene.locator('[data-folio-spread]');
  await button.waitFor();
  const geometry = await scene.evaluate(el => {
    const region = el.querySelector('.st-folio-scroll');
    const stage = el.querySelector('.st-folio-stage');
    return { height: region.offsetHeight, stage: stage.offsetHeight, start: region.getBoundingClientRect().top + scrollY,
      sticky: getComputedStyle(stage).top, stagePosition: getComputedStyle(stage).position };
  });
  const steps = [];
  for (let distance = -480; distance < Math.max(geometry.height, 850); distance += 100) {
    await page.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), geometry.start + distance);
    await page.waitForTimeout(135);
    steps.push(await scene.evaluate((el, distance) => {
      const cards = [...el.querySelectorAll('[data-folio-sheet]')];
      return { distance, viewport: innerHeight, sheetTitleY: cards.map(c => Math.round(c.querySelector('h3').getBoundingClientRect().top)),
        distinctTitles: cards.filter(c => {
          const a = c.querySelector('h3 a');
          const r = a.getBoundingClientRect();
          return r.top >= 0 && r.bottom <= innerHeight && a.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2));
        }).length, transformed: cards.filter(c => !!c.style.transform).length };
    }, distance));
  }
  await fs.writeFile(path.join(out, 'collection-after.json'), JSON.stringify({ geometry, steps }, null, 2));
  assert.notEqual(geometry.stagePosition, 'sticky');
  assert.equal(geometry.height, geometry.stage);
  assert(steps.some(step => step.transformed));
  const six = steps.find(step => step.distinctTitles === 6);
  assert(six && six.distance <= 120, 'The six links should arrive together');
  await button.click();
  assert.equal(await button.getAttribute('aria-pressed'), 'true');
  assert.equal(await scene.locator('[data-folio-sheet]').evaluateAll(items => items.filter(e => e.style.transform).length), 0);
  await button.click();
  const destination = scene.getByRole('link', { name: 'Laser Hair Reduction', exact: true });
  await destination.focus();
  assert.equal(await scene.locator('[data-folio-sheet]').evaluateAll(items => items.filter(e => e.style.transform).length), 0);
  await destination.press('Enter');
  await page.waitForURL('**/laser-hair-reduction/');
  const video = page.video();
  await context.close();
  await video.saveAs(path.join(out, 'collection-after.webm'));
  report.journeys.push('Motion enabled scroll, pause and resume, stable keyboard focus, and a real treatment permalink.');
}

async function interactions(browser, report) {
  const context = await session(browser, { viewport: { width: 390, height: 900 }, hasTouch: true, reducedMotion: 'reduce',
    recordVideo: { dir: path.join(out, 'raw-video'), size: { width: 390, height: 900 } } });
  await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: base });
  const page = await context.newPage();
  await page.goto(base + '/');
  const atlas = page.locator('[data-v4-interface="care-atlas-v1"]');
  const choice = atlas.locator('[data-atlas-choice="laser"]');
  await choice.tap();
  assert.equal(await choice.getAttribute('aria-expanded'), 'true');
  assert.equal(await atlas.locator('#atlas-laser img').count(), 0);
  await atlas.locator('#atlas-laser').getByRole('link', { name: 'Laser Hair Reduction', exact: true }).tap();
  await page.waitForURL('**/laser-hair-reduction/');
  const notes = page.locator('[data-v4-interface="visit-notes-v1"]');
  await notes.locator('summary').tap();
  await notes.locator('input').first().check();
  assert.match(await notes.locator('[role="status"]').innerText(), /1 reading point/);
  assert.equal(await page.locator('.clinical-results').count(), 0);

  await page.goto(base + '/locations/');
  await page.locator('[data-v3-clinic-choice="paloura"]').tap();
  const card = page.locator('[data-v3-clinic-panel="paloura"]');
  await card.getByRole('button', { name: /copy.*address/i }).tap();
  await card.locator('[data-copied]').waitFor();
  assert.match(await page.locator('[data-v3-visit-status]').innerText(), /copied/);

  await page.goto(base + '/treatments/');
  await page.locator('[data-v4-category-select]').selectOption({ label: 'Pigmentation and laser treatments' });
  assert.equal(await page.locator('[data-v4-directory-group]:visible').count(), 1);
  const video = page.video();
  await context.close();
  await video.saveAs(path.join(out, 'atlas-notes-clinics.webm'));
  report.journeys.push('Touch atlas selection and guide, visit notes, comparator and confirmed clipboard state, and directory filtering with reduced motion.');
}

async function fallback(browser, report) {
  const context = await session(browser, { javaScriptEnabled: false, viewport: { width: 320, height: 900 } });
  const page = await context.newPage();
  await page.goto(base + '/');
  assert.equal(await page.locator('[data-folio-sheet] h3 a:visible').count(), 6);
  assert.equal(await page.locator('[data-atlas-panel]:visible').count(), 6);
  assert.equal(await page.locator('[data-folio-spread]:visible').count(), 0);
  await page.locator('[data-atlas-choice="laser"]').click();
  await page.waitForURL('**/#atlas-laser');
  for (const [route, count] of [['/conditions/', 53], ['/treatments/', 52]]) {
    await page.goto(base + route);
    assert.equal(await page.locator('[data-v4-directory-entry]').count(), count);
  }
  await page.goto(base + '/treatments/acne-scar-treatment/?clinical-results-review=1');
  assert.equal(await page.locator('.clinical-results').count(), 0);
  const asset = await context.request.get(base + '/assets/images/clinical-results/acne-scar-treatment/acne-scar-treatment-01.webp');
  assert.equal(asset.status(), 404);
  assert.equal(asset.headers()['cache-control'], 'no-store');
  await context.close();
  report.journeys.push('No-JS collection and atlas links, full directories, and a release-like request that refuses both gallery markup and the direct asset.');
}

(async () => {
  await fs.mkdir(path.join(out, 'after'), { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME_PATH });
  const report = { base, layouts: [], journeys: [], journeyErrors: [] };
  try {
    for (const journey of [collection, interactions, fallback]) {
      try { await journey(browser, report); }
      catch (error) { report.journeyErrors.push({ name: journey.name, error: String(error) }); }
    }
    await capture(browser, report);
    assert(report.layouts.every(row => row.status === 200 && row.headings === 1 && !row.overflow
      && !row.broken && !row.errors.length && !row.axe.length && row.photoWidth <= 298.1 && row.footerText >= 14),
    'Layout or accessibility failure in browser report');
    assert(!report.journeyErrors.length, 'Journey failures in browser report');
  } finally {
    await browser.close();
    await fs.writeFile(path.join(out, 'browser-report.json'), JSON.stringify(report, null, 2));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
