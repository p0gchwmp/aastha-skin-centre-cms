/**
 * Stage 4 & Stage 5 Browser Verification & Screenshot Capture
 * AASTHA 2.0 — CREATIVE DIRECTOR'S BRIEF V3 (SKIN, SEEN DIFFERENTLY)
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');

const BASE_URL = 'http://127.0.0.1:8003/?prototype=interactive-v3';
const OUT_DIR = 'C:/Projects/aastha-skin-centre-cms/audit-artifacts/v3';
const STORYBOARD_HTML = 'file:///C:/Projects/aastha-skin-centre-cms/audit-artifacts/v3/v3-experience-storyboard-visual.html';

fs.mkdirSync(OUT_DIR, { recursive: true });

(async () => {
  const browser = await chromium.launch({ headless: true });
  const report = {
    capturedAt: new Date().toISOString(),
    previewUrl: BASE_URL,
    viewports: {},
    interactions: {},
    consoleErrors: [],
    brokenImages: []
  };

  try {
    // 1. Render Stage 2 Experience Storyboard Visual Sheet (if not already rendered)
    const storyboardOut = path.join(OUT_DIR, 'v3-experience-storyboard-5-frames.png');
    if (!fs.existsSync(storyboardOut)) {
      const ctx = await browser.newContext({ viewport: { width: 1560, height: 1100 } });
      const page = await ctx.newPage();
      await page.goto(STORYBOARD_HTML, { waitUntil: 'networkidle', timeout: 20000 });
      await page.waitForTimeout(800);
      await page.screenshot({
        path: storyboardOut,
        fullPage: true
      });
      await ctx.close();
      console.log('Captured Stage 2 5-frame storyboard sheet.');
    } else {
      console.log('Stage 2 storyboard sheet already exists, reusing.');
    }

    // 2. Desktop 1440x900 (Opening Cover, Pulse Transition, Interactive Skin Index States, Drag Rail)
    {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
      const page = await ctx.newPage();
      page.on('pageerror', (err) => report.consoleErrors.push(err.message));

      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(700);

      // Check overflow & broken images at 1440x900
      const metrics900 = await page.evaluate(() => {
        const doc = document.documentElement;
        const imgs = Array.from(document.querySelectorAll('img'));
        const broken = imgs
          .filter((i) => !i.complete || i.naturalWidth === 0)
          .map((i) => i.src);
        const portrait = document.querySelector('.ssd-archival-plate__img');
        const portraitRect = portrait ? portrait.getBoundingClientRect() : null;
        return {
          scrollWidth: doc.scrollWidth,
          clientWidth: doc.clientWidth,
          overflowX: doc.scrollWidth - doc.clientWidth,
          broken,
          portraitWidth: portraitRect ? Math.round(portraitRect.width) : null,
          portraitNaturalWidth: portrait ? portrait.naturalWidth : null
        };
      });
      report.viewports['1440x900'] = metrics900;
      if (metrics900.broken.length) report.brokenImages.push(...metrics900.broken);

      // Capture Experience 01: Opening Cover (Default Lens: 01 Acne & Scars)
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x900-cover.png'),
        fullPage: false
      });

      // Test Cover Interactive Lens Switcher -> Click 02 Pigmentation
      await page.click('[data-ssd-lens-btn="pigmentation"]');
      await page.waitForTimeout(250);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x900-cover-lens-pigmentation.png'),
        fullPage: false
      });
      // Reset cover lens to acne
      await page.click('[data-ssd-lens-btn="acne"]');
      await page.waitForTimeout(180);

      // Scroll to Experience 02: Editorial Transition (#ssd-pulse)
      await page.locator('#ssd-pulse').scrollIntoViewIfNeeded();
      await page.waitForTimeout(900);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x900-transition.png'),
        fullPage: false
      });

      // Scroll to Experience 03: The Skin Index (#ssd-skin-index)
      await page.locator('#ssd-skin-index').scrollIntoViewIfNeeded();
      await page.waitForTimeout(500);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-stage-01-acne.png'),
        fullPage: false
      });

      // Interact: Click 02 Pigmentation & Melasma + click Symptom Chip 2 + Pin 2
      await page.click('[data-ssd-concern="pigmentation"]');
      await page.waitForTimeout(260);
      await page.click('[data-ssd-chip="2"]');
      await page.click('[data-ssd-pin="2"]');
      await page.waitForTimeout(200);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-stage-02-pigmentation.png'),
        fullPage: false
      });

      // Interact: Click NIRO-inspired Edge-Peeking Next-Domain Stamp -> advances to 03 Hair Loss & Scalp
      await page.click('[data-ssd-next-stamp]');
      await page.waitForTimeout(280);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-stage-03-hair.png'),
        fullPage: false
      });

      // Interact: Click 05 Laser Dermatology (Full-Bleed Nocturnal Espresso-Wine Dark Mode!)
      await page.click('[data-ssd-concern="laser"]');
      await page.waitForTimeout(320);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-stage-05-laser-nocturne.png'),
        fullPage: false
      });

      // Scroll to Experience 04 Lead-In: Treatment Exhibition Rail
      await page.locator('#ssd-exhibition').scrollIntoViewIfNeeded();
      await page.waitForTimeout(350);
      await page.click('[data-ssd-rail-next]');
      await page.waitForTimeout(450);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x900-exhibition.png'),
        fullPage: false
      });

      await ctx.close();
      console.log('Captured Desktop 1440x900 & interactive states.');
    }

    // 3. Desktop 1440x1000 (Cover + Full Page)
    {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
      const page = await ctx.newPage();
      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(600);
      const metrics1000 = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth
      }));
      report.viewports['1440x1000'] = metrics1000;

      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x1000-cover.png'),
        fullPage: false
      });
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-desktop-1440x1000-full.png'),
        fullPage: true
      });
      await ctx.close();
      console.log('Captured Desktop 1440x1000.');
    }

    // 4. Tablet 768x1024
    {
      const ctx = await browser.newContext({ viewport: { width: 768, height: 1024 } });
      const page = await ctx.newPage();
      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(600);
      const metrics768 = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth
      }));
      report.viewports['768x1024'] = metrics768;

      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-tablet-768x1024-cover.png'),
        fullPage: false
      });
      await page.locator('#ssd-skin-index').scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-tablet-768x1024-stage.png'),
        fullPage: false
      });
      await ctx.close();
      console.log('Captured Tablet 768x1024.');
    }

    // 5. Mobile 390x844 (Cover, Stage, Nocturne Stage, Full Page)
    {
      const ctx = await browser.newContext({
        viewport: { width: 390, height: 844 },
        isMobile: true,
        hasTouch: true
      });
      const page = await ctx.newPage();
      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(600);

      const metrics390 = await page.evaluate(() => {
        const doc = document.documentElement;
        const portrait = document.querySelector('.ssd-archival-plate__img');
        const h1 = document.querySelector('.ssd-masthead');
        return {
          scrollWidth: doc.scrollWidth,
          clientWidth: doc.clientWidth,
          overflowX: doc.scrollWidth - doc.clientWidth,
          portraitVisibleInViewport: portrait ? portrait.getBoundingClientRect().top < 844 : false,
          headlineVisibleInViewport: h1 ? h1.getBoundingClientRect().top < 844 : false
        };
      });
      report.viewports['390x844'] = metrics390;

      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-mobile-390x844-cover.png'),
        fullPage: false
      });

      await page.locator('#ssd-skin-index').scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      await page.click('[data-ssd-ribbon="pigmentation"]');
      await page.waitForTimeout(250);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-mobile-390x844-stage.png'),
        fullPage: false
      });

      await page.click('[data-ssd-ribbon="laser"]');
      await page.waitForTimeout(250);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-mobile-390x844-stage-laser.png'),
        fullPage: false
      });

      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-mobile-390x844-full.png'),
        fullPage: true
      });
      await ctx.close();
      console.log('Captured Mobile 390x844.');
    }

    // 6. Reduced Motion Verification (1440x900)
    {
      const ctx = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        reducedMotion: 'reduce'
      });
      const page = await ctx.newPage();
      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(500);
      await page.screenshot({
        path: path.join(OUT_DIR, 'v3-reduced-motion.png'),
        fullPage: false
      });
      await ctx.close();
      console.log('Captured Reduced Motion.');
    }

    // 7. Short Interaction Video (.webm) at 1440x900
    {
      const videoDir = path.join(OUT_DIR, 'video-tmp');
      fs.mkdirSync(videoDir, { recursive: true });
      const ctx = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        recordVideo: { dir: videoDir, size: { width: 1440, height: 900 } }
      });
      const page = await ctx.newPage();
      await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 30000 });
      await page.waitForTimeout(700);

      // 1) Toggle Cover Clinical Lens
      await page.click('[data-ssd-lens-btn="pigmentation"]');
      await page.waitForTimeout(600);
      await page.click('[data-ssd-lens-btn="hair"]');
      await page.waitForTimeout(600);

      // 2) Scroll to Experience 02 (#ssd-pulse)
      await page.evaluate(() => window.scrollTo({ top: 820, behavior: 'smooth' }));
      await page.waitForTimeout(900);

      // 3) Scroll to Experience 03 (#ssd-skin-index)
      await page.locator('#ssd-skin-index').scrollIntoViewIfNeeded();
      await page.waitForTimeout(700);

      // 4) Cycle concerns, anatomical pins, symptom chips & edge-peeking Next-Domain stamp
      await page.click('[data-ssd-concern="pigmentation"]');
      await page.waitForTimeout(650);
      await page.click('[data-ssd-pin="2"]');
      await page.waitForTimeout(500);
      await page.click('[data-ssd-chip="2"]');
      await page.waitForTimeout(550);
      await page.click('[data-ssd-next-stamp]');
      await page.waitForTimeout(650);
      await page.click('[data-ssd-concern="laser"]');
      await page.waitForTimeout(800);

      // 5) Scroll to Treatment Exhibition & advance rail
      await page.locator('#ssd-exhibition').scrollIntoViewIfNeeded();
      await page.waitForTimeout(650);
      await page.click('[data-ssd-rail-next]');
      await page.waitForTimeout(700);

      const video = page.video();
      await ctx.close();
      if (video) {
        const recordedPath = await video.path();
        const destVideo = path.join(OUT_DIR, 'v3-interaction-demo.webm');
        fs.copyFileSync(recordedPath, destVideo);
        console.log('Saved interaction video:', destVideo);
      }
    }

    fs.writeFileSync(
      path.join(OUT_DIR, 'v3-verification-report.json'),
      JSON.stringify(report, null, 2)
    );
    console.log('Verification report written:', JSON.stringify(report, null, 2));
  } finally {
    await browser.close();
  }
})();
