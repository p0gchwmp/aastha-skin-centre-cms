// Browser evidence for the two loopback Wagtail previews. External requests are blocked.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const axe = require('axe-core');

const out = path.resolve(process.argv[2]);
const interactionsOnly = process.argv.includes('--interactions-only');
const family = process.argv.find(argument => argument.startsWith('--family='))?.slice(9);
const base = 'http://127.0.0.1:9040';
const candidate = 'http://127.0.0.1:9041';
const chrome = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const routes = {
  home: ['/', '#treatment-collection'],
  exhibition: ['/', '#treatment-exhibition'],
  treatments: ['/treatments/', '[data-v4-directory-spread]'],
  concerns: ['/conditions/', '[data-v4-directory-spread]'],
  folio: ['/treatments/fractional-co2-laser/', '#folio-title'],
  doctor: ['/dr-cheena-langer/', '.v4-physician-cover'],
  journal: ['/blog/', '#journal-index'],
  article: ['/blog/acne-like-eruptions/', '[data-reading-compass]'],
};
const report = { pages: [], interactions: {}, errors: [], accessibility: [] };
const settle = ms => new Promise(resolve => setTimeout(resolve, ms));
async function snapshot(page, element, name) {
  await element.evaluate(async node => {
    window.scrollTo({top:window.scrollY + node.getBoundingClientRect().top - 12,behavior:'instant'});
    const visibleImages = [...node.querySelectorAll('img')].filter(img => {
      const rect = img.getBoundingClientRect();
      return rect.top < innerHeight && rect.bottom > 0 && rect.width > 0;
    });
    await Promise.race([
      Promise.all(visibleImages.map(img => img.decode().catch(() => {}))),
      new Promise(resolve => setTimeout(resolve, 1500)),
    ]);
  });
  await page.screenshot({ path: path.join(out, name + '.png'), animations: 'disabled' });
}

async function launch(browser, width, extras) {
  const context = await browser.newContext({
    viewport: {width, height: width >= 960 ? 900 : 780}, hasTouch: width <= 390,
    isMobile: width <= 390, ...extras,
  });
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    return url.hostname === '127.0.0.1' || url.protocol === 'data:' ? route.continue() : route.abort();
  });
  const page = await context.newPage();
  page.on('pageerror', error => report.errors.push({url: page.url(), message: error.message}));
  page.on('console', message => {
    if (message.type() === 'error' && !message.text().includes('net::ERR_BLOCKED_BY_CLIENT')) {
      report.errors.push({url: page.url(), message: message.text()});
    }
  });
  page.on('response', response => {
    if (response.status() >= 400) report.errors.push({url: response.url(), status: response.status()});
  });
  return {context, page};
}
async function open(page, server, route) {
  const response = await page.goto(server + route);
  assert.equal(response.status(), 200);
  await page.evaluate(() => document.fonts.ready.then(() => true));
}
async function card(page, index) {
  const button = page.locator('.v4-catalogue-filters button').nth(index);
  if (await button.isVisible()) await button.click();
  else await page.locator('[data-v4-category-select]').selectOption({index});
}
async function fullAudit(page, key) {
  await page.evaluate(axe.source);
  const result = await page.evaluate(() => window.axe.run(document, {
    runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa']},
  }));
  report.accessibility.push({ key, violations: result.violations.map(({id, impact, nodes}) => ({
    id, impact, nodes: nodes.map(node => node.target),
  })) });
}
async function record(browser, filename, width, scenario) {
  const {context, page} = await launch(browser, width, {recordVideo: {
    dir: path.join(out,'recordings'), size: {width, height: width <= 390 ? 780 : 900},
  }});
  const recording = page.video();
  let succeeded = false;
  try { await scenario(page); succeeded = true; } finally { await context.close(); }
  if (succeeded) await recording.saveAs(path.join(out, filename + '.webm'));
}
async function run() {
  await fs.mkdir(out, { recursive: true });
  if (interactionsOnly || family) {
    const previous = JSON.parse(await fs.readFile(path.join(out, 'browser.json'), 'utf8'));
    Object.assign(report, {
      pages: previous.pages.filter(page => page.key !== family),
      accessibility: previous.accessibility.filter(page => page.key !== family),
      errors: previous.errors,
      interactions: family ? previous.interactions : {},
    });
  }
  const browser = await chromium.launch({executablePath: chrome, args: ['--enable-unsafe-swiftshader']});
  try {
    for (const width of interactionsOnly ? [] : [1440, 768, 390, 320]) {
      for (const [edition, server] of [['before', base], ['after', candidate]]) {
        const {context, page} = await launch(browser, width);
        for (const [key, [route, selector]] of Object.entries(routes)) {
          if (family && key !== family) continue;
          await open(page, server, route);
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true,
                       key + ' overflow at ' + width);
          if (key === 'treatments' && width === 1440) {
            await card(page, 3);
            await settle(560);
          }
          if (key === 'concerns' && width === 1440) await card(page, 2);
          await snapshot(page, page.locator(selector).first(), [edition, key, width].join('-'));
          const delivery = await page.evaluate(() => performance.getEntriesByType('resource')
            .filter(entry => new URL(entry.name).pathname.endsWith('.js'))
            .map(entry => ({name: new URL(entry.name).pathname, bytes: entry.encodedBodySize})));
          report.pages.push({edition, key, width, delivery,
            transferredJavaScript: delivery.reduce((sum, entry) => sum + entry.bytes, 0)});
          if (edition === 'after' && width === 390 && key !== 'exhibition') await fullAudit(page, key);
        }
        await context.close();
        console.log(edition, width, 'rendered');
      }
    }
    if (family) {
      assert.deepEqual(report.errors, []);
      return;
    }
    await record(browser,'01-home-scroll',1440,async page => {
      await open(page, candidate, '/');
      const control = page.locator('[data-v12-scroll]');
      await control.click();
      await page.waitForFunction(() => document.querySelector('[data-v12-scroll]').getAttribute('aria-pressed') === 'true');
      const region = page.locator('.v5-collection .st-folio-scroll');
      await region.evaluate(node => node.scrollIntoView({block:'start'}));
      const poses = [];
      for (const distance of [75, 150, 190, 260, 300]) {
        await page.mouse.move(720, 600);
        await page.mouse.wheel(0,distance);
        await settle(575);
        poses.push(await page.locator('.v5-collection [data-folio-sheet]').first().getAttribute('style'));
      }
      assert(new Set(poses).size > 2);
      await page.locator('#treatment-exhibition').evaluate(node => node.scrollIntoView({block:'start'}));
      await settle(850);
      await page.mouse.wheel(0,225);
      await settle(780);
      report.interactions.home = { measuredPoses: new Set(poses).size, lenisToggled: true };
    });
    await record(browser,'02-treatment-atlas',1440,async page => {
      await open(page,candidate,'/treatments/');
      const spread = page.locator('[data-v4-directory-spread]');
      const layout = new Set();
      for (const index of [1,2,3,4,5,6]) {
        await card(page,index);
        await settle(500);
        layout.add(await spread.evaluate(node => [
          getComputedStyle(node).gridTemplateAreas,
          getComputedStyle(node.querySelector('[data-v4-directory-preview]')).gridTemplateColumns,
          getComputedStyle(node.querySelector('.v8-discovery-window')).aspectRatio,
        ].join(':')));
      }
      assert.equal(layout.size,6);
      await page.goBack();
      const hash = new URL(page.url()).hash.slice(1);
      assert.equal(await spread.getAttribute('data-premium-category'),hash);
      report.interactions.treatment = { layouts: layout.size, restoredHash: hash };
    });
    await record(browser,'03-concern-spines-mobile',390,async page => {
      await open(page,candidate,'/conditions/');
      await card(page,2);
      await settle(600);
      assert.equal(await page.locator('[data-v4-directory-group]:visible').count(),1);
      const first = page.locator('[data-v4-directory-group]:visible h3 a').first();
      await first.scrollIntoViewIfNeeded();
      const dock = await page.locator('.st-mobile-contact').boundingBox();
      const link = await first.boundingBox();
      assert(link.y + link.height < dock.y);
      const destination = await first.getAttribute('href');
      await Promise.all([page.waitForURL(candidate+destination),first.tap()]);
      await page.goBack();
      await settle(650);
      report.interactions.concerns = { tapDestination:destination, dockClearance:dock.y-link.y-link.height };
    });
    await record(browser,'04-clinical-folio',1440,async page => {
      await open(page,candidate,routes.folio[0]);
      const tab = page.locator('[data-folio-drag]');
      await tab.scrollIntoViewIfNeeded();
      const rect = await tab.boundingBox();
      await page.mouse.move(rect.x+rect.width/2,rect.y+rect.height/2);
      await page.mouse.down();
      await page.mouse.move(rect.x-260,rect.y+rect.height/2,{steps:22});
      await page.mouse.up();
      await settle(680);
      assert.equal(await page.locator('[data-folio-toggle]').getAttribute('aria-pressed'),'true');
      await page.locator('.v12-material summary').click();
      const light = page.getByRole('slider',{name:'Light angle'});
      await light.focus();
      await page.keyboard.press('End');
      await page.waitForFunction(() => document.querySelector('.v12-material output').value === '95%');
      const canvas = page.locator('.v12-swatch canvas');
      await canvas.waitFor({state:'visible'});
      assert(await canvas.evaluate(node => node.clientWidth === node.parentElement.clientWidth));
      const pull = page.getByRole('button',{name:'Move light',exact:false});
      await pull.scrollIntoViewIfNeeded();
      const handle = await pull.boundingBox();
      await page.mouse.move(handle.x+handle.width/2,handle.y+handle.height/2);
      await page.mouse.down();
      await page.mouse.move(handle.x-140,handle.y+handle.height/2,{steps:16});
      await page.mouse.up();
      await settle(650);
      assert.notEqual(await light.inputValue(),'95');
      await page.screenshot({path:path.join(out,'after-folio-material-1440.png')});
      report.interactions.folio = { dragOpened:true, webGLVisible:await canvas.isVisible(), keyboardLight:95, draggedLight:await light.inputValue() };
      await page.locator('.v12-material summary').click();
      await canvas.waitFor({state:'detached'});
      await page.locator('.v12-material summary').click();
      await canvas.waitFor({state:'visible'});
      report.interactions.folio.reopenedWithFreshCanvas = true;
    });
    await record(browser,'06-folio-mobile-sheet',390,async page => {
      await open(page,candidate,routes.folio[0]);
      const openSheet = page.locator('[data-folio-sheet-open]');
      await openSheet.tap();
      const sheet = page.locator('[data-folio-sheet]');
      await page.waitForFunction(() => document.querySelector('[data-folio-sheet]').open);
      await settle(620);
      await page.screenshot({path:path.join(out,'after-folio-sheet-390.png')});
      await sheet.locator('[data-folio-sheet-close]').tap();
      await page.waitForFunction(() => !document.querySelector('[data-folio-sheet]').open);
      await settle(420);
      assert(await openSheet.evaluate(node => node === document.activeElement));
      report.interactions.folio.mobileSheetTouchAndFocus = true;
    });
    await record(browser,'05-doctor-journal',1440,async page => {
      await open(page,candidate,routes.doctor[0]);
      const nav = page.locator('.v4-physician-contents');
      await nav.getByRole('link',{name:'Clinical focus'}).click();
      await settle(600);
      assert.equal(await nav.getByRole('link',{name:'Clinical focus'}).getAttribute('aria-current'),'location');
      await open(page,candidate,routes.journal[0]);
      await page.getByText('Preview articles',{exact:true}).click();
      const sampler = page.locator('.v12-sampler-panel');
      await sampler.getByRole('button',{name:'Next article'}).press('Enter');
      await sampler.getByText('2 / 10',{exact:true}).waitFor();
      await settle(850);
      await page.screenshot({path:path.join(out,'after-journal-sampler-1440.png')});
      await open(page,candidate,routes.article[0]);
      const next = page.getByRole('button',{name:'Next section'});
      await next.press('Enter');
      await page.waitForFunction(() => document.querySelector('[data-reading-count]').textContent.startsWith('Section 2'));
      await settle(700);
      report.interactions.editorial = { activePhysicianChapter:true, previewStep:'2 / 10', articleKeyboardChapter:true };
    });
    const {context, page} = await launch(browser, 390, {reducedMotion:'reduce'});
    await open(page, candidate, routes.folio[0]);
    await page.locator('[data-folio-sheet-open]').tap();
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('[data-folio-sheet]').evaluate(node => node.open),false);
    await page.locator('.v12-material summary').tap();
    assert.equal(await page.locator('.v12-swatch canvas').isVisible(),false);
    await context.close();
    const noScript = await launch(browser,320,{javaScriptEnabled:false});
    await open(noScript.page,candidate,'/conditions/');
    assert.equal(await noScript.page.locator('[data-v4-directory-entry]:visible').count(),53);
    await open(noScript.page,candidate,'/treatments/');
    assert.equal(await noScript.page.locator('[data-v4-directory-entry]:visible').count(),52);
    await noScript.context.close();
    const noGL = await launch(browser,1440);
    await noGL.page.addInitScript(() => {
      const context = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function(type,...options) {
        return /^webgl/.test(type) ? null : context.call(this,type,...options);
      };
    });
    await open(noGL.page,candidate,routes.folio[0]);
    await noGL.page.locator('.v12-material summary').click();
    await noGL.page.getByRole('slider',{name:'Light angle'}).press('Home');
    assert.equal(await noGL.page.locator('.v12-material output').textContent(),'5%');
    assert.equal(await noGL.page.locator('.v12-swatch canvas').isVisible(),false);
    await noGL.context.close();
    report.interactions.alternatives = { reducedMotion:true, noJavaScript:true, unavailableWebGL:true, mobileSheetEscape:true };
    const booking = await launch(browser,390);
    await booking.page.addInitScript(() => {
      window.previewOpen = [];
      window.open = url => { window.previewOpen.push(url); return null; };
    });
    await open(booking.page,candidate,'/book-appointment/');
    const form = booking.page.locator('[data-appointment-form]');
    await form.locator('[name=name]').fill('Local Preview Visitor');
    await form.locator('[name=mobile]').fill('9000000000');
    await form.locator('[name=clinic]').selectOption({label:'Paloura Chowk'});
    await form.locator('[name=concern]').selectOption({label:'Hair fall or scalp concern'});
    const consent = form.locator('[name=consent]');
    const submit = form.locator('[type=submit]');
    assert.equal(await consent.isChecked(),false);
    await submit.tap();
    assert.equal(await booking.page.evaluate(() => window.previewOpen.length),0);
    await consent.check();
    await submit.tap();
    const destinations = await booking.page.evaluate(() => window.previewOpen.map(url => new URL(url).hostname));
    assert.deepEqual(destinations,['wa.me']);
    await booking.context.close();
    report.interactions.booking = { consentInitiallyOff:true, rejectedBeforeConsent:true, interceptedAfterConsent:true };
    assert.deepEqual(report.errors, []);
  } finally {
    await browser.close();
    await fs.writeFile(path.join(out,'browser.json'),JSON.stringify(report,null,2));
  }
}
run().catch(error => { console.error(error); process.exitCode=1; });
