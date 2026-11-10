const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');

const origin = process.env.STUDIO_REVIEW_ORIGIN || 'http://127.0.0.1:8825';
const output = process.argv[2] || 'audit-artifacts/completion-batch-3';
const mode = process.argv[3] || 'after';
const routes = {
  home: '/', concerns: '/conditions/', treatments: '/treatments/', condition: '/treatments/acne-treatment/',
  peels: '/treatments/chemical-peels/', journal: '/blog/', article: '/blog/post-acne-dark-marks/',
  'oily-skin': '/blog/oily-skin-and-acne/', physician: '/dr-cheena-langer/', about: '/about/',
  clinics: '/locations/', karan: '/locations/karan-nagar/', paloura: '/locations/paloura/',
  contact: '/contact/', booking: '/book-appointment/', search: '/search/?query=acne',
  missing: '/batch3-example-missing/',
};
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];

async function context(browser, options) {
  const ctx = await browser.newContext(options);
  await ctx.route('**/*', route => new URL(route.request().url()).origin === origin
    ? route.continue() : route.abort());
  return ctx;
}

async function capture(browser, report) {
  for (const width of [1440, 768, 390, 320]) {
    const ctx = await context(browser, { viewport: { width, height: 900 }, hasTouch: width <= 390, reducedMotion: 'reduce' });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const [name, route] of Object.entries(routes)) {
      const file = path.join(output, mode, `${name}-${width}.png`);
      const existing = mode === 'before' && await fs.stat(file).catch(() => null);
      if (existing && name !== 'home') continue;
      const response = await page.goto(origin + route, { waitUntil: 'load' });
      const row = { name, width, status: response.status(), errors: errors.splice(0) };
      Object.assign(row, await page.evaluate(() => ({
        overflow: Math.max(0, document.documentElement.scrollWidth - innerWidth),
        headings: document.querySelectorAll('main h1').length,
        brokenImages: [...document.images].filter(image => image.currentSrc && image.complete && !image.naturalWidth)
          .map(image => new URL(image.currentSrc).pathname),
      })));
      if (mode === 'after' && [1440, 390].includes(width)) {
        const axe = await new AxeBuilder({ page }).withTags(tags).analyze();
        row.axe = axe.violations.map(item => ({ id: item.id, targets: item.nodes.map(node => node.target) }));
      }
      report.layouts.push(row);
      if (!existing) await page.screenshot({ path: file, animations: 'disabled' });
      if (name === 'home') {
        const homeJournal = page.locator('#skin-journal');
        await homeJournal.evaluate(section => section.scrollIntoView({ block: 'start', behavior: 'instant' }));
        await homeJournal.locator('img').evaluateAll(images => Promise.all(images.map(image => {
          image.loading = 'eager';
          return image.decode().catch(() => {});
        })));
        await page.screenshot({ path: path.join(output, mode, `home-journal-${width}.png`), animations: 'disabled' });
      }
    }
    await ctx.close();
  }
}

async function desktop(browser, report) {
  const ctx = await context(browser, {
    viewport: { width: 1440, height: 900 }, recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 1152, height: 720 } },
  });
  const page = await ctx.newPage();
  await page.goto(origin + '/blog/');
  const filter = page.getByLabel('Filter articles');
  await filter.focus();
  await filter.pressSequentially('zzzz', { delay: 90 });
  assert(await page.getByText('Try another word', { exact: false }).isVisible());
  await filter.fill('dark marks');
  const dark = page.getByRole('link', { name: 'Post-Acne Dark Marks', exact: true });
  assert(await dark.isVisible());
  await page.screenshot({ path: path.join(output, 'after', 'journal-filter-1440.png') });
  await dark.press('Enter');
  await page.waitForURL('**/post-acne-dark-marks/');
  assert(await page.locator('.v4-pih-plate').isVisible());
  assert.equal(await page.locator('.v4-pih-plate img').count(), 0);
  await page.goto(origin + '/treatments/chemical-peels/');
  const chapter = page.getByRole('navigation', { name: 'Before your visit' }).getByRole('link').first();
  const anchor = await chapter.getAttribute('href');
  await chapter.press('Enter');
  await page.waitForFunction(expected => location.hash === expected, anchor);
  assert(await page.locator(anchor).isVisible());
  await page.locator('#visit-reading-points summary').press('Enter');
  await page.locator('#visit-reading-points input').first().check();
  assert.match(await page.locator('[data-v3-points-status]').innerText(), /1 reading point/i);
  await page.goto(origin + '/search/');
  const query = page.getByRole('searchbox', { name: 'Concern, treatment or article' });
  await query.fill('acne');
  await query.press('Enter');
  await page.waitForURL('**/search/?query=acne');
  assert.match(await page.locator('.v4-search-count').innerText(), /published result/);
  const video = page.video();
  await ctx.close();
  await video.saveAs(path.join(output, 'journal-guide-search.webm'));
  report.journeys.push('Keyboard article filter, empty state, P02 typographic cover, procedure section link, visit notes and site search.');
}

async function touch(browser, report) {
  const ctx = await context(browser, {
    viewport: { width: 390, height: 900 }, hasTouch: true, reducedMotion: 'reduce',
    recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 390, height: 900 } },
  });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin });
  const page = await ctx.newPage();
  await page.goto(origin + '/contact/');
  const card = page.locator('[data-v4-address-card]').first();
  const copy = card.getByRole('button', { name: 'Copy address' });
  await copy.tap();
  await copy.locator('xpath=self::*[@data-copied]').waitFor();
  assert.equal(await card.locator('[role="status"]').innerText(), 'Branch address copied.');
  const address = await copy.getAttribute('data-v4-copy-address');
  assert.equal(await page.evaluate(() => navigator.clipboard.readText()), address);
  const otherCard = page.locator('[data-v4-address-card]').last();
  assert.equal(await otherCard.locator('[role="status"]').innerText(), '');
  await page.evaluate(() => Object.defineProperty(navigator.clipboard, 'writeText', {
    value: async () => { throw new Error('denied for test'); },
  }));
  await otherCard.getByRole('button', { name: 'Copy address' }).tap();
  assert.match(await otherCard.locator('[role="status"]').innerText(), /^Copy unavailable/);
  assert.equal(await otherCard.locator('[data-copied]').count(), 0);
  await page.goto(origin + '/book-appointment/');
  assert.equal(await page.locator('[data-v4-request-readiness][data-ready]').count(), 0);
  const form = page.locator('[data-appointment-form]');
  await form.locator('button[type="submit"]').tap();
  await page.locator('[data-v4-request-errors]').waitFor();
  await form.locator('[name="name"]').fill('Local Review');
  await form.locator('[name="mobile"]').fill('7000000000');
  await form.locator('[name="clinic"]').selectOption('Karan Nagar');
  await form.locator('[name="concern"]').selectOption('Acne or pimples');
  assert.equal(await page.locator('[data-v4-request-readiness][data-ready]').count(), 0);
  await form.locator('[name="consent"]').check();
  await page.locator('[data-v4-request-readiness][data-ready]').waitFor();
  await page.evaluate(() => {
    window.localReviewDrafts = [];
    window.open = url => window.localReviewDrafts.push(String(url));
  });
  await form.locator('button[type="submit"]').tap();
  const drafts = await page.evaluate(() => window.localReviewDrafts);
  assert.equal(drafts.length, 1);
  assert.equal(new URL(drafts[0]).hostname, 'wa.me');
  assert.match(new URL(drafts[0]).searchParams.get('text'), /Clinic: Karan Nagar/);
  await page.goto(origin + '/batch3-example-missing/');
  const query = page.getByRole('searchbox');
  await query.fill('peels');
  await page.getByRole('button', { name: 'Search', exact: true }).tap();
  await page.waitForURL('**/search/?query=peels');
  const video = page.video();
  await ctx.close();
  await video.saveAs(path.join(output, 'touch-contact-booking-recovery.webm'));
  report.journeys.push('Reduced-motion touch copy success and failure on separate branch cards, booking validation and 404 recovery search.');
}

async function fallback(browser, report) {
  const ctx = await context(browser, { javaScriptEnabled: false, viewport: { width: 320, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(origin + '/blog/');
  assert.equal(await page.locator('[data-journal-story]:visible').count(), 10);
  assert.equal(await page.locator('[data-v4-journal-find]:visible').count(), 0);
  await page.getByRole('link', { name: 'Oily Skin and Acne', exact: true }).click();
  const chapter = page.getByRole('navigation', { name: 'In this article' }).getByRole('link').first();
  const anchor = await chapter.getAttribute('href');
  await chapter.click();
  await page.waitForFunction(expected => location.hash === expected, anchor);
  assert(await page.locator(anchor).isVisible());
  for (const [route, count] of [['/conditions/', 53], ['/treatments/', 52]]) {
    await page.goto(origin + route);
    assert.equal(await page.locator('[data-v4-directory-entry]').count(), count);
  }
  await page.goto(origin + '/book-appointment/');
  assert(await page.getByRole('link', { name: 'Request directly on WhatsApp' }).isVisible());
  await ctx.close();
  report.journeys.push('At 320px without JS, all journal and directory entries remain available, chapter anchors work and booking offers direct reception links.');
}

(async () => {
  await fs.mkdir(path.join(output, mode), { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME_PATH });
  const report = { origin, mode, layouts: [], journeys: [] };
  try {
    if (mode === 'after') {
      for (const journey of [desktop, touch, fallback]) {
        try { await journey(browser, report); } catch (error) { (report.journeyErrors ||= []).push(String(error)); }
      }
    }
    await capture(browser, report);
    assert(report.layouts.every(row => row.status === (row.name === 'missing' ? 404 : 200)
      && row.overflow === 0 && row.headings === 1 && !row.brokenImages.length && !row.errors.length && !row.axe?.length),
    'Layout or accessibility failures in report');
    assert(!report.journeyErrors, 'Journey failures in report');
  } finally {
    await browser.close();
    await fs.writeFile(path.join(output, `browser-${mode}.json`), JSON.stringify(report, null, 2));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
