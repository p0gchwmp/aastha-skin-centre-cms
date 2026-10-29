const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const path = require('path');
const fs = require('fs');

const outDir = path.resolve(__dirname, '../audit-artifacts/living-skin');
if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

const URL = 'http://127.0.0.1:8003/?prototype=living-skin';

(async () => {
  const browser = await chromium.launch({ headless: true });
  const telemetry = {};

  // 1. Desktop 1440x900 + Interaction Video Recording
  console.log('Capturing Desktop 1440x900 + Interaction Video...');
  const ctx900 = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    recordVideo: { dir: outDir, size: { width: 1440, height: 900 } }
  });
  const page900 = await ctx900.newPage();
  await page900.goto(URL, { waitUntil: 'networkidle', timeout: 30000 });
  await page900.waitForTimeout(500);

  // Subtle pointer move across cover
  await page900.mouse.move(980, 360, { steps: 8 });
  await page900.waitForTimeout(300);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-desktop-1440x900-cover.png') });

  // Scroll to transition band
  await page900.evaluate(() => window.scrollTo({ top: 560, behavior: 'instant' }));
  await page900.waitForTimeout(350);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-desktop-1440x900-transition.png') });

  // Scroll to Concern Stage (01 Acne) framed at top of section
  await page900.evaluate(() => {
    const el = document.getElementById('lse-concerns');
    if (el) window.scrollTo({ top: el.offsetTop - 24, behavior: 'instant' });
  });
  await page900.waitForTimeout(400);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-stage-01-acne.png') });

  // Interact: 02 Melasma & Pigment + Chip 1
  await page900.locator('[data-lse-concern="pigmentation"]').click();
  await page900.waitForTimeout(300);
  await page900.locator('[data-lse-chip="1"]').click();
  await page900.waitForTimeout(250);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-stage-02-pigmentation.png') });

  // Interact: 03 Hair Fall & Scalp + Chip 2
  await page900.locator('[data-lse-concern="hair"]').click();
  await page900.waitForTimeout(300);
  await page900.locator('[data-lse-chip="2"]').click();
  await page900.waitForTimeout(250);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-stage-03-hair.png') });

  // Interact: 05 Rashes & Medical Skin
  await page900.locator('[data-lse-concern="medical"]').click();
  await page900.waitForTimeout(300);
  await page900.screenshot({ path: path.join(outDir, 'living-skin-stage-05-medical.png') });

  // Collect DOM & image telemetry
  telemetry.desktop900 = await page900.evaluate(() => {
    const imgs = Array.from(document.querySelectorAll('main.lse-main img')).map((img) => ({
      src: img.getAttribute('src'),
      complete: img.complete,
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight
    }));
    const activeConcern = document.querySelector('[data-lse-stage]')?.getAttribute('data-active-concern');
    const pullText = document.querySelector('[data-lse-pull]')?.textContent?.trim();
    const linkHref = document.querySelector('[data-lse-link]')?.getAttribute('href');
    return {
      images: imgs,
      brokenCount: imgs.filter((i) => !i.complete || i.naturalWidth === 0).length,
      activeConcern,
      pullText,
      linkHref,
      horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth
    };
  });

  const video = page900.video();
  await ctx900.close();
  if (video) {
    const vPath = await video.path();
    const destVideo = path.join(outDir, 'living-skin-interaction-demo.webm');
    if (fs.existsSync(vPath)) {
      fs.copyFileSync(vPath, destVideo);
    }
  }

  // 2. Desktop 1440x1000
  console.log('Capturing Desktop 1440x1000...');
  const ctx1000 = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
  const page1000 = await ctx1000.newPage();
  await page1000.goto(URL, { waitUntil: 'networkidle', timeout: 30000 });
  await page1000.waitForTimeout(500);
  await page1000.screenshot({ path: path.join(outDir, 'living-skin-desktop-1440x1000-cover.png') });
  await page1000.screenshot({ path: path.join(outDir, 'living-skin-desktop-1440x1000-full.png'), fullPage: true });
  await ctx1000.close();

  // 3. Mobile 390x844
  console.log('Capturing Mobile 390x844...');
  const ctxMob = await browser.newContext({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true
  });
  const pageMob = await ctxMob.newPage();
  await pageMob.goto(URL, { waitUntil: 'networkidle', timeout: 30000 });
  await pageMob.waitForTimeout(500);
  await pageMob.screenshot({ path: path.join(outDir, 'living-skin-mobile-390x844-cover.png') });
  await pageMob.locator('#lse-concerns').scrollIntoViewIfNeeded();
  await pageMob.waitForTimeout(350);
  await pageMob.screenshot({ path: path.join(outDir, 'living-skin-mobile-390x844-stage.png') });
  await pageMob.screenshot({ path: path.join(outDir, 'living-skin-mobile-390x844-full.png'), fullPage: true });

  telemetry.mobile390 = await pageMob.evaluate(() => ({
    horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth,
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth
  }));
  await ctxMob.close();

  // 4. Reduced Motion State
  console.log('Capturing Reduced-Motion State...');
  const ctxRM = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    reducedMotion: 'reduce'
  });
  const pageRM = await ctxRM.newPage();
  await pageRM.goto(URL, { waitUntil: 'networkidle', timeout: 30000 });
  await pageRM.waitForTimeout(400);
  await pageRM.screenshot({ path: path.join(outDir, 'living-skin-reduced-motion.png') });
  telemetry.reducedMotion = await pageRM.evaluate(() => {
    const track = document.querySelector('[data-lse-marquee-track]');
    return {
      animationName: track ? getComputedStyle(track).animationName : null
    };
  });
  await ctxRM.close();

  fs.writeFileSync(path.join(outDir, 'living-skin-telemetry.json'), JSON.stringify(telemetry, null, 2));
  await browser.close();
  console.log('Done capturing Living Skin Editorial.');
})();
