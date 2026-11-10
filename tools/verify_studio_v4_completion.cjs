/* Run against the isolated Studio V4 server. Requires Playwright and @axe-core/playwright. */
const { mkdir, writeFile } = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');

const base = process.env.STUDIO_REVIEW_URL || 'http://127.0.0.1:8795';
const output = process.argv[2] || 'audit-artifacts/completion/browser';
const routes = {
  home: '/', concerns: '/conditions/', treatments: '/treatments/',
  condition: '/treatments/eczema-atopic-dermatitis-treatment/',
  procedure: '/treatments/fractional-co2-laser/',
  doctor: '/dr-cheena-langer/', journal: '/blog/',
  article: '/blog/post-acne-dark-marks/', locations: '/locations/',
  karan: '/locations/karan-nagar/', paloura: '/locations/paloura/',
  booking: '/book-appointment/', search: '/search/?query=acne',
  contact: '/contact/', about: '/about/', policy: '/medical-disclaimer/',
};
const axeRoutes = new Set(['concerns', 'treatments', 'condition', 'procedure', 'article', 'booking']);

async function context(browser, options) {
  const current = await browser.newContext(options);
  await current.route('**/*', route => new URL(route.request().url()).origin === base
    ? route.continue() : route.abort());
  return current;
}

async function evidence(browser, report) {
  for (const width of [1440, 768, 390, 320]) {
    const current = await context(browser, {
      viewport: { width, height: width > 760 ? 900 : 840 },
      hasTouch: width < 761, reducedMotion: 'reduce',
    });
    const page = await current.newPage();
    const pageErrors = [];
    page.on('pageerror', error => pageErrors.push(error.message));
    for (const [name, route] of Object.entries(routes)) {
      const errorsFrom = pageErrors.length;
      const response = await page.goto(base + route, { waitUntil: 'load' });
      await page.locator('[data-v4]').waitFor();
      const layout = await page.evaluate(() => ({
        overflow: Math.max(0, document.documentElement.scrollWidth - innerWidth),
        h1s: document.querySelectorAll('main h1').length,
        brokenImages: [...document.images].filter(img =>
          img.complete && img.currentSrc && !img.naturalWidth
        ).map(img => new URL(img.currentSrc).pathname),
      }));
      const result = { name, route, width, status: response.status(), ...layout,
        errors: pageErrors.slice(errorsFrom) };
      if (axeRoutes.has(name) && [1440, 390].includes(width)) {
        const axe = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
        result.axe = axe.violations.map(item => ({ id: item.id, impact: item.impact, nodes: item.nodes.map(node => node.target) }));
      }
      if (axeRoutes.has(name) || [1440, 390].includes(width)) {
        await page.screenshot({ path: path.join(output, name + '-' + width + '.png'), animations: 'disabled' });
      }
      report.layouts.push(result);
    }
    await current.close();
  }
}

async function journeys(browser, report) {
  const current = await context(browser, {
    viewport: { width: 1280, height: 880 },
    recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 1024, height: 704 } },
  });
  const page = await current.newPage();
  await page.goto(base + routes.concerns);
  await page.getByRole('button', { name: 'Children’s dermatology' }).or(
    page.getByRole('button', { name: "Children's dermatology" })
  ).click();
  const children = page.locator('#childrens-dermatology');
  assert(await children.isVisible());
  assert.equal(await page.locator('[data-v4-directory-group]:visible').count(), 1);
  await children.getByRole('link', { name: 'Childhood eczema' }).focus();
  assert.match(await page.locator('[data-v4-preview-title]').innerText(), /eczema/i);
  await page.screenshot({ path: path.join(output, 'concerns-childhood-preview.png') });
  await page.getByRole('button', { name: 'All categories' }).click();
  await page.getByRole('searchbox').fill('hormonal acne');
  assert(await page.getByRole('link', { name: 'Hormonal acne', exact: true }).isVisible());
  await page.getByRole('link', { name: 'Hormonal acne', exact: true }).press('Enter');
  await page.waitForURL('**/treatments/acne-treatment/');
  await page.locator('.v4-condition-index a').first().click();
  assert.match(page.url(), /#/);
  report.journeys.push('Category filter, focus preview, text search, shared concern destination and chapter link');

  await page.goto(base + routes.procedure);
  const folio = page.locator('[data-v4-visit-leaf]');
  await page.locator('#published-guide').scrollIntoViewIfNeeded();
  await folio.waitFor({ state: 'visible' });
  const canvas = folio.locator('canvas');
  await canvas.scrollIntoViewIfNeeded();
  const { x, y, width, height } = await canvas.boundingBox();
  await page.mouse.move(x + width * .9, y + height * .35);
  await page.mouse.down();
  await page.mouse.move(x + width * .45, y + height * .35, { steps: 18 });
  await page.screenshot({ path: path.join(output, 'procedure-fold-drag.png') });
  await page.mouse.up();
  await page.locator('#visit-reading-points[open]').waitFor();
  await folio.getByRole('button').press('Enter');
  await page.locator('#visit-reading-points[open]').waitFor({ state: 'detached' });
  report.journeys.push('Pointer-driven fold opens Wagtail-sourced visit notes, keyboard closes');

  await page.goto(base + routes.booking);
  await page.evaluate(() => { window.open = url => { window.studioReviewWhatsApp = url; }; });
  await page.locator('[name=name]').fill('Local Review');
  await page.locator('[name=mobile]').fill('9000000000');
  await page.locator('[name=clinic]').selectOption({ label: 'Paloura Chowk' });
  await page.locator('[name=concern]').selectOption({ label: 'Acne or pimples' });
  await page.locator('[name=consent]').check();
  await page.getByRole('button', { name: 'Continue on WhatsApp' }).click();
  const whatsapp = await page.evaluate(() => window.studioReviewWhatsApp);
  assert.match(whatsapp, /^https:\/\/wa.me\/917006613362/);
  assert.match(decodeURIComponent(whatsapp), /Paloura Chowk/);
  assert.match(await page.locator('.v4-consultation-policy').innerText(), /₹500[\s\S]*10 days/);
  const booking = await page.locator('main').innerText();
  assert.match(booking, /11:00 AM–3:00 PM/);
  assert.match(booking, /6:00 PM–8:00 PM/);
  assert.equal(await page.locator('[name=patient_type], [name=opd_number]').count(), 0);
  report.journeys.push('Local consultation policy and branch hours, WhatsApp URL intercepted before transmission');
  const video = page.video();
  await current.close();
  await video.saveAs(path.join(output, 'directory-fold-and-booking.webm'));

  const mobile = await context(browser, { viewport: { width: 390, height: 840 }, hasTouch: true });
  const touch = await mobile.newPage();
  await touch.goto(base + '/');
  await touch.locator('[data-st-menu] > summary').tap();
  await touch.locator('[data-st-menu] a[href="/conditions/"]').first().tap();
  await touch.waitForURL('**/conditions/');
  await touch.getByRole('button', { name: 'Acne, pimples and scars', exact: true }).tap();
  await touch.locator('#acne-pimples-and-scars article').first().locator('summary').tap();
  assert(await touch.locator('#acne-pimples-and-scars details[open]').first().isVisible());
  report.journeys.push('Touch menu opens concern directory, category and native guide disclosure');
  await mobile.close();

  const fallback = await context(browser, { javaScriptEnabled: false, reducedMotion: 'reduce' });
  const plain = await fallback.newPage();
  await plain.goto(base + routes.concerns);
  assert(await plain.getByRole('link', { name: 'Teenage acne', exact: true }).isVisible());
  await plain.goto(base + routes.procedure);
  assert(!await plain.locator('[data-v4-visit-leaf]').isVisible());
  await plain.locator('#visit-reading-points summary').click();
  assert(await plain.locator('#visit-reading-points[open]').count());
  report.journeys.push('No-script source links, native chapter navigation and visit notes');
  await fallback.close();
}

(async () => {
  await mkdir(output, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME_PATH });
  const report = { layouts: [], journeys: [] };
  try {
    await journeys(browser, report);
    await evidence(browser, report);
  } catch (error) {
    report.runnerError = error.message;
    throw error;
  } finally {
    await browser.close();
    await writeFile(path.join(output, 'browser-report.json'), JSON.stringify(report, null, 2));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
