/** Responsive comparisons and browser checks against the loopback CMS workbench. */
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const modules = process.env.AASTHA_BROWSER_MODULES || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules';
const { chromium } = require(path.join(modules, 'playwright'));
const { AxeBuilder } = require(path.join(modules, '@axe-core/playwright'));
const origin = 'http://127.0.0.1:8018';
const out = path.resolve('audit-artifacts/sitewide-richness-review');
const routes = [
  '/', '/dr-cheena-langer/', '/treatments/acne-treatment/',
  '/treatments/hair-fall-treatment/', '/treatments/laser-tattoo-removal/',
  '/treatments/', '/conditions/', '/blog/', '/blog/oily-skin-and-acne/',
  '/locations/', '/locations/karan-nagar/', '/locations/paloura/',
  '/book-appointment/', '/contact/', '/about/', '/search/?query=acne', '/privacy-policy/',
];
const sizes = [[1920,1080], [1440,900], [1280,800], [768,1024], [390,844], [375,812], [320,800]];
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];
const report = {
  sourceSha: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  captures: [], axe: [], interactions: [], variants: [], errors: [],
};
const slug = route => route.split('?')[0].replace(/^\/|\/$/g, '').replaceAll('/', '-') || 'home';

async function load(page, route, before = false) {
  const url = new URL(route, origin);
  if (before) url.searchParams.set('prototype', 'complete');
  const response = await page.goto(url.href, { waitUntil: 'load' });
  assert.equal(response.status(), 200, route);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => {
    const home = document.querySelector('[data-flagship]');
    return !home || home.dataset.ready === 'true';
  });
}

async function snapshot(page, route, width, before = false) {
  await load(page, route, before);
  assert.equal(await page.locator('[data-richness]').count(), before ? 0 : 1, route);
  const checks = await page.evaluate(() => ({
    headings: document.querySelectorAll('h1').length,
    overflow: document.documentElement.scrollWidth - innerWidth,
    broken: [...document.images].filter(img => img.complete && img.currentSrc && !img.naturalWidth).map(img => img.currentSrc),
  }));
  const variant = before ? 'before' : 'after';
  const file = `${variant}/${slug(route)}-${width}.jpg`;
  await page.screenshot({ path: path.join(out, file), quality: 88, animations: 'disabled' });
  report.captures.push({ route, width, variant, file, ...checks });
  if ([1440, 390].includes(width) && !before) {
    const results = await new AxeBuilder({ page }).withTags(tags).analyze();
    report.axe.push({ route, width, violations: results.violations });
  }
  const section = {
    '/': '.fl-atlas-stage',
    '/treatments/acne-treatment/': '.ce-reading-layout',
    '/blog/': '.ce-journal-index',
    '/blog/oily-skin-and-acne/': '.ce-reading-layout',
    '/book-appointment/': '.ce-booking-content',
  }[route];
  if ([1440, 390].includes(width) && section) {
    await page.locator(section).first().evaluate(el => el.scrollIntoView({ block: 'start' }));
    await page.screenshot({
      path: path.join(out, variant, `${slug(route)}-${width}-chapter.jpg`),
      quality: 88, animations: 'disabled',
    });
  }
}

async function verifyInteractions(browser) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, hasTouch: true });
  page.on('pageerror', error => report.errors.push(error.message));
  await load(page, '/treatments/acne-treatment/');
  await page.locator('.ce-toc summary').click();
  const link = page.locator('.ce-toc nav a').nth(2);
  const hash = await link.getAttribute('href');
  await link.click();
  await page.waitForFunction(anchor => location.hash === anchor &&
    document.querySelector(`.ce-toc a[href="${anchor}"]`).getAttribute('aria-current') === 'location', hash);
  assert.equal(await page.locator('.ce-toc details').evaluate(el => el.open), false);
  await page.waitForFunction(() => {
    const progress = document.querySelector('[data-reading-progress]');
    return !progress.hidden && Number(progress.firstElementChild.style.transform.match(/\d+(?:\.\d+)?/)?.[0]) > 0;
  });
  await page.locator('.sr-back-to-contents a').click();
  assert.equal(await page.locator('.ce-toc details').evaluate(el => el.open), true);
  report.interactions.push('Mobile guide jump, current section, progress and return link');

  await page.locator('[data-motion-preference] button').click();
  await load(page, '/');
  assert.equal(await page.locator('[data-motion-toggle]').getAttribute('aria-pressed'), 'true');
  await page.locator('[data-motion-toggle]').click();
  assert.equal(await page.locator('[data-motion-toggle]').getAttribute('aria-pressed'), 'false');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await load(page, '/blog/oily-skin-and-acne/');
  assert.equal(await page.locator('[data-motion-preference]').isVisible(), false);
  assert.equal(await page.locator('[data-reading-progress]').isVisible(), false);
  assert.equal(await page.locator('.ce-prose').isVisible(), true);
  report.interactions.push('Pause carries between guides and homepage, reduced motion preserves content');

  await load(page, '/treatments/');
  const overview = page.locator('.sr-guide-preview').first();
  await overview.locator('summary').click();
  assert.equal(await overview.locator('p').isVisible(), true);
  await page.screenshot({ path: path.join(out, 'catalogue-overview.png') });
  await load(page, '/blog/');
  await page.locator('.sr-issue-index summary').click();
  const issueLink = page.locator('.sr-issue-index a').first();
  const story = await issueLink.getAttribute('href');
  await issueLink.click();
  await page.waitForFunction(anchor => location.hash === anchor, story);
  report.interactions.push('Catalogue overview and journal issue index');

  await load(page, '/book-appointment/');
  await page.locator('[data-appointment-form] button[type=submit]').click();
  await page.locator('[name=name][aria-invalid=true]').waitFor();
  assert(await page.locator('#request-error-name').isVisible());
  await page.screenshot({ path: path.join(out, 'inline-request-error.png') });
  await page.locator('[name=name]').fill('Local review');
  assert.equal(await page.locator('#request-error-name').isVisible(), false);
  report.interactions.push('Native field error appears and clears while correcting input');

  const variants = {
    complete: '[data-folio] .rf-folio-sheets',
    'cms-v37': '[data-v37-hero]',
    flagship: '[data-flagship]:not([data-rich])',
    'flagship-rich': '[data-flagship][data-rich]',
    'living-skin': '[data-lse-root]',
    v3: '[data-ssd-dock]',
    'art-direction-v4': '[data-v4-shell]',
    v5: '[data-v5]',
    'v5-1': '[data-v51]',
    direction1: '.v37-atlas',
    direction2: '.v37-atelier',
  };
  for (const [name, marker] of Object.entries(variants)) {
    await load(page, `/?prototype=${name}`);
    assert.equal(await page.locator('[data-richness]').count(), 0, name);
    assert(await page.locator(marker).count() > 0, name);
    report.variants.push({ name, marker, status: 200, isolated: true });
  }
  await page.close();
  const noScript = await browser.newPage({ javaScriptEnabled: false, viewport: { width: 390, height: 844 } });
  await noScript.goto(origin + '/treatments/acne-treatment/');
  assert(await noScript.locator('.ce-prose').isVisible());
  assert(await noScript.locator('.ce-toc nav a').first().isVisible());
  assert.equal(await noScript.locator('[data-motion-preference]').isVisible(), false);
  report.interactions.push('Guide contents and published body available with JavaScript disabled');
  await noScript.close();
}

async function run() {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  try {
    if (process.argv.includes('--interactions')) {
      await verifyInteractions(browser);
      return;
    }
    const context = await browser.newContext({ reducedMotion: 'reduce' });
    const page = await context.newPage();
    page.on('pageerror', error => report.errors.push(error.message));
    for (const [width, height] of sizes) {
      await page.setViewportSize({ width, height });
      for (const route of routes) {
        await snapshot(page, route, width);
        if ([1440, 390].includes(width)) await snapshot(page, route, width, true);
      }
      console.log(`Captured ${width}px`);
    }
    assert(report.captures.every(result => result.headings === 1 && result.overflow === 0 && !result.broken.length));
    assert(report.axe.every(result => !result.violations.length));
    assert.equal(report.errors.length, 0);
  } finally {
    await browser.close();
  }
}

run().then(() => { report.status = 'passed'; }).catch(error => {
  report.status = 'failed';
  report.failure = error.stack;
  console.error(error);
  process.exitCode = 1;
}).finally(() => {
  const filename = process.argv.includes('--interactions') ? 'richness-interactions.json' : 'responsive-audit.json';
  fs.writeFileSync(path.join(out, filename), JSON.stringify(report, null, 2));
});
