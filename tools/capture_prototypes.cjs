const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const path = require('path');
const fs = require('fs');

const outDir = path.resolve(__dirname, '../audit-artifacts/prototypes');
if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

const targets = [
  { name: 'baseline-v37', url: 'http://127.0.0.1:8003/' },
  { name: 'prototype-direction1-atlas', url: 'http://127.0.0.1:8003/?prototype=direction1' },
  { name: 'prototype-direction2-atelier', url: 'http://127.0.0.1:8003/?prototype=direction2' }
];

(async () => {
  const browser = await chromium.launch({ headless: true });
  const report = {};

  for (const t of targets) {
    console.log(`Capturing ${t.name}...`);
    const dContext = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
    const dPage = await dContext.newPage();
    await dPage.goto(t.url, { waitUntil: 'networkidle', timeout: 30000 });
    await dPage.waitForTimeout(600);

    await dPage.screenshot({ path: path.join(outDir, `${t.name}-desktop-hero.png`) });
    await dPage.evaluate(() => window.scrollBy(0, 920));
    await dPage.waitForTimeout(400);
    await dPage.screenshot({ path: path.join(outDir, `${t.name}-desktop-mid.png`) });
    await dPage.evaluate(() => window.scrollTo(0, 0));
    await dPage.waitForTimeout(300);
    await dPage.screenshot({ path: path.join(outDir, `${t.name}-desktop-full.png`), fullPage: true });

    // Capture interactive states & telemetry
    if (t.name === 'prototype-direction1-atlas') {
      // 1. Click Concern Tab 02 (Melasma & Dyschromia)
      const tab2 = dPage.locator('[data-concern-key="pigmentation"]');
      await tab2.click();
      await dPage.waitForTimeout(400);
      await dPage.locator('#atlas-drawer').scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction1-interaction-dossier-pigmentation.png') });

      // 2. Click Scalp & Hairline in Route Finder + Symptom 1
      await dPage.locator('[data-route-area="scalp"]').click();
      await dPage.waitForTimeout(250);
      await dPage.locator('#atlas-finder').scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction1-interaction-routefinder-scalp.png') });

      // 3. Click Next on Kinetic Treatment Rail
      await dPage.locator('[data-atlas-rail-next]').click();
      await dPage.waitForTimeout(500);
      await dPage.locator('#atlas-treatments').scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction1-interaction-rail-scrolled.png') });
    }

    if (t.name === 'prototype-direction2-atelier') {
      // 1. Click Zone II (Scalp & Follicular Unit) in Diagnostic Matrix
      await dPage.locator('[data-matrix-zone="scalp"]').click();
      await dPage.waitForTimeout(400);
      await dPage.locator('#mono-matrix').scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction2-interaction-matrix-scalp.png') });

      // 2. Click Next on Treatment Exhibition Folio
      await dPage.locator('[data-folio-next]').click();
      await dPage.waitForTimeout(500);
      await dPage.locator('#mono-folio').scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction2-interaction-folio-scrolled.png') });

      // 3. Expand Chapter 02 in Consultation Storyboard
      const step2Btn = dPage.locator('[data-storyboard-step]').nth(1).locator('.sb-trigger');
      await step2Btn.click();
      await dPage.waitForTimeout(350);
      await step2Btn.scrollIntoViewIfNeeded();
      await dPage.waitForTimeout(250);
      await dPage.screenshot({ path: path.join(outDir, 'direction2-interaction-storyboard-step2.png') });
    }

    // Collect image & contrast telemetry
    report[t.name] = await dPage.evaluate(() => {
      const imgs = Array.from(document.querySelectorAll('img')).map((img) => ({
        src: img.getAttribute('src'),
        complete: img.complete,
        naturalWidth: img.naturalWidth
      }));
      const brokenImages = imgs.filter((i) => !i.complete || i.naturalWidth === 0);
      const headings = Array.from(document.querySelectorAll('h1, h2, h3')).map((h) => {
        const cs = getComputedStyle(h);
        return { text: h.textContent.trim().slice(0, 45), color: cs.color };
      });
      return { totalImages: imgs.length, brokenImages, headings };
    });

    await dContext.close();

    // Mobile capture
    const mContext = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true
    });
    const mPage = await mContext.newPage();
    await mPage.goto(t.url, { waitUntil: 'networkidle', timeout: 30000 });
    await mPage.waitForTimeout(600);
    await mPage.screenshot({ path: path.join(outDir, `${t.name}-mobile-hero.png`) });
    await mPage.screenshot({ path: path.join(outDir, `${t.name}-mobile-full.png`), fullPage: true });
    await mContext.close();
  }

  fs.writeFileSync(path.join(outDir, 'prototype-telemetry.json'), JSON.stringify(report, null, 2));
  await browser.close();
  console.log('Done capturing prototypes and interactive states.');
})();
