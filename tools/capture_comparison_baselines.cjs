const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const path = require('path');
const fs = require('fs');

const OUT_DIR = path.resolve(__dirname, '../audit-artifacts/capture-baselines');
fs.mkdirSync(OUT_DIR, { recursive: true });

async function capture(url, label) {
  console.log(`Starting captures for ${label} (${url})...`);
  const browser = await chromium.launch();

  // Desktop (1440x1000)
  try {
    const context = await browser.newContext({
      viewport: { width: 1440, height: 1000 },
      deviceScaleFactor: 1
    });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(2000); // let fonts & motion settle

    const dtViewport = path.join(OUT_DIR, `${label}-desktop-viewport.png`);
    await page.screenshot({ path: dtViewport, fullPage: false });
    console.log(`Captured ${dtViewport}`);

    const dtFull = path.join(OUT_DIR, `${label}-desktop-full.png`);
    await page.screenshot({ path: dtFull, fullPage: true });
    console.log(`Captured ${dtFull}`);
    await context.close();
  } catch (err) {
    console.error(`Error capturing desktop ${label}:`, err.message);
  }

  // Mobile (390x844)
  try {
    const context = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
      deviceScaleFactor: 2
    });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(2000);

    const mbViewport = path.join(OUT_DIR, `${label}-mobile-viewport.png`);
    await page.screenshot({ path: mbViewport, fullPage: false });
    console.log(`Captured ${mbViewport}`);

    const mbFull = path.join(OUT_DIR, `${label}-mobile-full.png`);
    await page.screenshot({ path: mbFull, fullPage: true });
    console.log(`Captured ${mbFull}`);
    await context.close();
  } catch (err) {
    console.error(`Error capturing mobile ${label}:`, err.message);
  }

  await browser.close();
}

async function run() {
  await capture('http://127.0.0.1:8003/', 'current-cms');
  await capture('https://aastha-editorial-concept-preview.onrender.com/', 'concept-preview');
  console.log('Finished capturing all baselines!');
}

run().catch(console.error);
