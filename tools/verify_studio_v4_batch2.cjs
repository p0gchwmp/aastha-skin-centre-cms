/* Local Batch 2 screenshot, accessibility and journey capture. */
const { mkdir, writeFile } = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { default: AxeBuilder } = require('@axe-core/playwright');

const base = 'http://127.0.0.1:8811';
const lab = 'http://127.0.0.1:8812';
const output = process.argv[2] || 'audit-artifacts/completion-batch-2';
const routes = {
  home: '/', concerns: '/conditions/', treatments: '/treatments/',
  physician: '/dr-cheena-langer/', karan: '/locations/karan-nagar/', paloura: '/locations/paloura/',
  peels: '/treatments/chemical-peels/', about: '/about/', contact: '/contact/',
};
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];

async function context(browser, options) {
  const current = await browser.newContext(options);
  await current.route('**/*', route => [base, lab].includes(new URL(route.request().url()).origin)
    ? route.continue() : route.abort());
  return current;
}

async function screenshotPages(browser, report) {
  for (const width of [1440, 768, 390, 320]) {
    const current = await context(browser, {
      viewport: { width, height: 900 }, hasTouch: width <= 390, reducedMotion: 'reduce',
    });
    const page = await current.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const [name, route] of Object.entries(routes)) {
      const response = await page.goto(base + route, { waitUntil: 'load' });
      await page.locator('[data-v4]').waitFor();
      const dimensions = await page.evaluate(() => {
        const firstGuide = document.querySelector('[data-v4-directory-entry] h3 a');
        return {
          firstGuideTop: firstGuide ? Math.round(firstGuide.getBoundingClientRect().top) : null,
          overflow: Math.max(0, document.documentElement.scrollWidth - innerWidth),
          h1s: document.querySelectorAll('main h1').length,
          brokenImages: [...document.images].filter(img => img.complete && img.currentSrc && !img.naturalWidth)
            .map(img => new URL(img.currentSrc).pathname),
        };
      });
      const row = { name, width, status: response.status(), ...dimensions, errors: errors.splice(0) };
      if ([1440, 390].includes(width)) {
        const axe = await new AxeBuilder({ page }).withTags(tags).analyze();
        row.axe = axe.violations.map(item => ({ id: item.id, nodes: item.nodes.map(node => node.target) }));
      }
      report.layouts.push(row);
      await page.screenshot({ path: path.join(output, 'after', name + '-' + width + '.png'), animations: 'disabled' });
    }
    await current.close();
  }
}

async function desktopJourney(browser, report) {
  const current = await context(browser, {
    viewport: { width: 1440, height: 900 },
    recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 1152, height: 720 } },
  });
  const page = await current.newPage();
  await page.goto(base + '/conditions/');
  const preview = page.locator('[data-v4-directory-preview]');
  await page.getByRole('button', { name: 'Hair, scalp and unwanted hair', exact: true }).click();
  await page.waitForFunction(() => location.hash === '#hair-scalp-and-unwanted-hair');
  assert.equal(await page.locator('[data-v4-directory-group]:visible').count(), 1);
  assert.match(await preview.locator('[data-v4-preview-title]').innerText(), /Hair/i);
  const hairstyle = page.locator('#hair-scalp-and-unwanted-hair').getByRole('link', { name: 'Alopecia areata', exact: true });
  await hairstyle.focus();
  assert.match(await preview.locator('[data-v4-preview-title]').innerText(), /Alopecia/i);
  await page.screenshot({ path: path.join(output, 'after', 'concerns-focus-preview.png') });
  await page.getByRole('button', { name: 'All categories', exact: true }).click();
  await page.getByRole('searchbox').fill('childhood eczema');
  await page.getByRole('link', { name: 'Childhood eczema', exact: true }).press('Enter');
  await page.waitForURL('**/treatments/eczema-atopic-dermatitis-treatment/');
  report.journeys.push('Desktop category, focus preview, search and keyboard navigation to a shared published guide.');

  await page.goto(base + '/treatments/');
  assert.match(await preview.locator('[data-v4-preview-title]').innerText(), /Fractional/i);
  await page.getByRole('button', { name: 'Pigmentation and laser treatments', exact: true }).click();
  assert.match(await preview.locator('[data-v4-preview-category]').innerText(), /Pigmentation/);
  await page.screenshot({ path: path.join(output, 'after', 'treatments-category-preview.png') });
  report.journeys.push('Procedure-specific opening plate gives way to the chosen treatment category.');

  await page.goto(base + '/dr-cheena-langer/');
  const question = page.locator('#visit-questions summary').filter({ hasText: 'consultation fee' });
  await question.press('Enter');
  const answer = question.locator('..');
  assert.match(await answer.innerText(), /₹500[\s\S]*10 days/);
  await page.screenshot({ path: path.join(output, 'after', 'physician-fee-faq.png') });
  report.journeys.push('Keyboard opens the physician fee question and shows the CMS consultation policy.');

  const video = page.video();
  await current.close();
  await video.saveAs(path.join(output, 'directory-and-physician.webm'));
}

async function mobileAndFallback(browser, report) {
  const mobile = await context(browser, {
    viewport: { width: 390, height: 900 }, hasTouch: true, reducedMotion: 'reduce',
    recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 390, height: 900 } },
  });
  const touch = await mobile.newPage();
  await touch.goto(base + '/');
  await touch.locator('[data-st-menu] > summary').tap();
  await touch.locator('[data-st-menu] a[href="/conditions/"]').first().tap();
  await touch.waitForURL('**/conditions/');
  await touch.getByLabel('Filter by category').selectOption('childrens-dermatology');
  assert(await touch.getByRole('link', { name: 'Childhood eczema', exact: true }).isVisible());
  await touch.getByRole('link', { name: 'Childhood eczema', exact: true }).tap();
  await touch.waitForURL('**/treatments/eczema-atopic-dermatitis-treatment/');
  await touch.goto(base + '/locations/paloura/');
  const sunday = touch.locator('#visit-questions summary').filter({ hasText: 'Sunday' });
  await sunday.tap();
  assert.match(await sunday.locator('..').innerText(), /confirm Sunday clinic hours/);
  assert.equal(await touch.locator('a[href^="https://maps.app.goo.gl/"]').first().count(), 1);
  const mobileVideo = touch.video();
  await mobile.close();
  await mobileVideo.saveAs(path.join(output, 'touch-directory-and-clinic.webm'));
  report.journeys.push('Touch menu, native category picker, shared guide, branch directions and Sunday FAQ.');

  const fallback = await context(browser, { javaScriptEnabled: false, viewport: { width: 320, height: 900 } });
  const plain = await fallback.newPage();
  await plain.goto(base + '/conditions/');
  await plain.getByRole('navigation', { name: 'Jump to a category' }).getByRole('link', { name: 'Children’s dermatology' })
    .or(plain.getByRole('navigation', { name: 'Jump to a category' }).getByRole('link', { name: "Children's dermatology" })).click();
  assert.equal(await plain.locator('[data-v4-directory-entry]').count(), 53);
  assert(await plain.getByRole('link', { name: 'Childhood eczema', exact: true }).isVisible());
  await plain.goto(base + '/treatments/');
  assert.equal(await plain.locator('[data-v4-directory-entry]').count(), 52);
  await plain.goto(base + '/locations/karan-nagar/');
  const fee = plain.locator('#visit-questions summary').filter({ hasText: 'consultation' }).last();
  await fee.click();
  assert(await fee.locator('..').evaluate(detail => detail.open));
  report.journeys.push('No-JavaScript category jumps, all 53 concern labels and all 52 treatment entries, and native FAQs.');
  await plain.goto(lab);
  assert(await plain.getByRole('link', { name: 'Choose a Jammu clinic' }).isVisible());
  await fallback.close();
}

async function stepper(browser, report) {
  const current = await context(browser, {
    viewport: { width: 768, height: 900 },
    recordVideo: { dir: path.join(output, 'raw-video'), size: { width: 768, height: 900 } },
  });
  const page = await current.newPage();
  await page.goto(lab);
  const next = page.getByRole('button', { name: 'Next step' });
  await next.press('Enter');
  assert.equal(await page.locator(':focus').innerText(), 'Check with reception.');
  await next.click();
  assert.match(await page.getByRole('link', { name: 'Open the consultation form' }).getAttribute('href'), /\/book-appointment\/$/);
  await page.screenshot({ path: path.join(output, 'after', 'visit-stepper-768.png') });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.setViewportSize({ width: 320, height: 900 });
  await page.getByRole('button', { name: 'Previous step' }).click();
  await page.getByRole('button', { name: 'Choose a branch' }).click();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 320);
  const axe = await new AxeBuilder({ page }).withTags(tags).analyze();
  report.labAxe = axe.violations.map(item => item.id);
  await page.screenshot({ path: path.join(output, 'after', 'visit-stepper-320.png') });
  const video = page.video();
  await current.close();
  await video.saveAs(path.join(output, 'visit-stepper.webm'));
  report.journeys.push('Isolated stepper with keyboard focus, live CMS destinations, reduced motion and a 320-pixel layout.');
}

(async () => {
  await mkdir(path.join(output, 'after'), { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME_PATH });
  const report = { layouts: [], journeys: [] };
  try {
    await desktopJourney(browser, report);
    await mobileAndFallback(browser, report);
    await stepper(browser, report);
    await screenshotPages(browser, report);
    assert(report.layouts.every(row => row.status === 200 && row.overflow === 0 && row.h1s === 1
      && !row.brokenImages.length && !row.errors.length && !row.axe?.length), 'Layout or accessibility failures in report');
    assert(!report.labAxe.length, 'Lab accessibility failures in report');
  } catch (error) {
    report.runnerError = error.message;
    throw error;
  } finally {
    await browser.close();
    await writeFile(path.join(output, 'browser-report.json'), JSON.stringify(report, null, 2));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
