/**
 * AASTHA 2.0 — V4 ART-DIRECTION OVERHAUL
 * Browser Verification, Contact Sheet, Typography Comparison (A/B/C),
 * Multi-Viewport Screenshots, and Interaction Video Recording
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');

const BASE_ORIGIN = 'http://127.0.0.1:8003';
const V4_URL = BASE_ORIGIN + '/?prototype=art-direction-v4';
const OUT_DIR = 'C:/Projects/aastha-skin-centre-cms/audit-artifacts/v4-art-direction-review';
const ARTIFACT_DIR = 'C:/Users/GIGABYTE/.gemini/antigravity/brain/2da86179-4e90-433a-af12-39e8af8b5b26';

fs.mkdirSync(OUT_DIR, { recursive: true });

function copyToArtifactDir(filename) {
  const src = path.join(OUT_DIR, filename);
  const dst = path.join(ARTIFACT_DIR, filename);
  if (fs.existsSync(src)) {
    fs.copyFileSync(src, dst);
  }
}

function buildContactSheetHtml(doctorSrc) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Aastha 2.0 V4 — Curated Photography Moodboard & Contact Sheet (18 Items)</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 36px 44px;
    background: #F7F4ED;
    color: #292425;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1px solid rgba(41,36,37,0.18);
    padding-bottom: 18px;
    margin-bottom: 24px;
  }
  h1 {
    font-family: Georgia, serif;
    font-weight: 400;
    font-size: 28px;
    margin: 0 0 6px;
  }
  .subtitle {
    font-size: 13px;
    color: #564D4F;
    margin: 0;
  }
  .swatches {
    display: flex;
    gap: 10px;
  }
  .swatch {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    background: #FFFFFF;
    border: 1px solid rgba(41,36,37,0.15);
    padding: 4px 8px;
  }
  .dot {
    width: 14px;
    height: 14px;
    border: 1px solid rgba(0,0,0,0.15);
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 14px;
  }
  .card {
    background: #FFFFFF;
    border: 1px solid rgba(41,36,37,0.14);
    padding: 9px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .thumb {
    width: 100%;
    height: 145px;
    background: #E9E0D5;
    overflow: hidden;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 8px;
    font-size: 11px;
    color: #564D4F;
  }
  .thumb img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    margin: -8px;
    width: calc(100% + 16px);
    height: calc(100% + 16px);
  }
  .badge {
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 2px 5px;
    margin-bottom: 5px;
  }
  .b-clinic { background: #722C46; color: #FFF; }
  .b-unsplash { background: #D4DDD2; color: #292425; }
  .b-ref { background: #E9E0D5; color: #292425; }
  .b-reject { background: #F3E4DE; color: #722C46; }
  .title {
    font-weight: 600;
    font-size: 11.5px;
    margin: 0 0 3px;
  }
  .meta {
    font-size: 10px;
    line-height: 1.38;
    color: #564D4F;
    margin: 0;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <h1>Aastha 2.0 V4 — Curated Photography & Art-Direction Contact Sheet (18 Items)</h1>
      <p class="subtitle">Categories A–E · Visually Inspected Unbranded Assets, Prompt Benchmarks, Brand References & Rejected Candidates</p>
    </div>
    <div class="swatches">
      <div class="swatch"><span class="dot" style="background:#F7F4ED"></span>Warm Ivory #F7F4ED</div>
      <div class="swatch"><span class="dot" style="background:#E9E0D5"></span>Soft Stone #E9E0D5</div>
      <div class="swatch"><span class="dot" style="background:#E8C8BC"></span>Skin Blush #E8C8BC</div>
      <div class="swatch"><span class="dot" style="background:#D4DDD2"></span>Muted Sage #D4DDD2</div>
      <div class="swatch"><span class="dot" style="background:#722C46"></span>Aastha Wine #722C46</div>
      <div class="swatch"><span class="dot" style="background:#292425"></span>Charcoal #292425</div>
    </div>
  </div>
  <div class="grid">
    <div class="card">
      <div>
        <div class="thumb"><img src="${doctorSrc}" alt=""></div>
        <span class="badge b-clinic">01 · Approved Clinic Asset</span>
        <p class="title">Dr. Cheena Langer (596×900)</p>
      </div>
      <p class="meta">Owner: Aastha Skin Centre. Role: V4 Hero Upright Physician Card (<=255px, zero blend/tilt/stamp).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/skin-natural-light.jpg" alt=""></div>
        <span class="badge b-unsplash">02 · Usable · Unsplash License</span>
        <p class="title">Natural Daylight Portrait</p>
      </div>
      <p class="meta">By Stefan Stefancik (QXevDflbl8A). Role: Concern Spread 01 & Folio I (Acne & Scar Revision).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/skin-warm-profile.jpg" alt=""></div>
        <span class="badge b-unsplash">03 · Usable · Unsplash License</span>
        <p class="title">Warm Blush Freckle Study</p>
      </div>
      <p class="meta">By Jimmy Fermin (bQE0J0b26RQ). Role: Hero Lens 02 & Concern Spread 02 (Pigmentation & Tone).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/skin-freckles-closeup.jpg" alt=""></div>
        <span class="badge b-unsplash">04 · Usable · Unsplash License</span>
        <p class="title">Close-Up Epidermal Freckles</p>
      </div>
      <p class="meta">By Jabari Timothy (b1Hg7QI-zcc). Role: Hero Lens 01 & Treatment Folio II (Skin Texture & Tone).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/hair-crown-sunlight.jpg" alt=""></div>
        <span class="badge b-unsplash">05 · Usable · Unsplash License</span>
        <p class="title">Crown & Hair Fibre Study</p>
      </div>
      <p class="meta">By Adam Winger (WXmHwPcFamo). Role: Hero Lens 03 & Concern Spread 03 (Hair & Scalp).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/hair-dark-texture.jpg" alt=""></div>
        <span class="badge b-unsplash">06 · Usable · Unsplash License</span>
        <p class="title">Dark Hair Density & Volume</p>
      </div>
      <p class="meta">By Ayo Ogunseinde (6W4F62sN_yI). Role: Treatment Folio III (Hair & Scalp Restoration).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/space-travertine-daylight.jpg" alt=""></div>
        <span class="badge b-unsplash">07 · Usable · Unsplash License</span>
        <p class="title">Travertine & Daylight Sanctuary</p>
      </div>
      <p class="meta">By Roberto Nickson (rEJxpBskj3Q). Role: Concern Spread 04 & Folio IV (Calm Medical Skin).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/still-amber-apothecary.jpg" alt=""></div>
        <span class="badge b-unsplash">08 · Usable · Unsplash License</span>
        <p class="title">Amber Apothecary & Shadow</p>
      </div>
      <p class="meta">By Nataliya Melnychuk (513dBrMJ_5w). Unbranded. Role: Concern Spread 05 & Folio V (Laser & Light).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb"><img src="${BASE_ORIGIN}/assets/images/v4-editorial/still-linen-eucalyptus.jpg" alt=""></div>
        <span class="badge b-unsplash">09 · Usable · Unsplash License</span>
        <p class="title">Formulation Dropper & Linen</p>
      </div>
      <p class="meta">By Nataliya Melnychuk (d2w-_1LJioQ). Unbranded. Role: Concern Spread 06 & Folio VI (Aesthetics).</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#E8C8BC;color:#292425;font-family:Georgia,serif;font-size:13px">Unsplash NXEi84bhtq0<br>Muthia Ashifa Salsabella<br>(Natural Freckles & Pores)</div>
        <span class="badge b-unsplash">10 · Prompt Benchmark · Unsplash</span>
        <p class="title">Salsabella Macro Skin Study</p>
      </div>
      <p class="meta">Unsplash ID NXEi84bhtq0. Benchmark for unretouched freckles, pores & natural daylight skin tone.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#F3E4DE;color:#292425;font-family:Georgia,serif;font-size:13px">Unsplash C08I6jjfnxE<br>Yara Amaral<br>(Goioerê Close-Up Portrait)</div>
        <span class="badge b-unsplash">11 · Prompt Benchmark · Unsplash</span>
        <p class="title">Amaral Close-Up Freckle Study</p>
      </div>
      <p class="meta">Unsplash ID C08I6jjfnxE. Benchmark for intimate crop, warm skin warmth & human vulnerability.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#EFE9DF;color:#292425;font-family:Georgia,serif;font-size:13px">Typology Paris<br>typology.com<br>(Diagnostic Macro Skin)</div>
        <span class="badge b-ref">12 · Brand Reference Only</span>
        <p class="title">Typology Skin Diagnostics</p>
      </div>
      <p class="meta">Proprietary Copyright (Not Reusable). Reference for warm stone (#F6F5F2) diagnostic skin crops.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#E9E0D5;color:#292425;font-family:Georgia,serif;font-size:13px">Aesop<br>aesop.com<br>(Amber Glass & Stone)</div>
        <span class="badge b-ref">13 · Brand Reference Only</span>
        <p class="title">Aesop Architectural Still Life</p>
      </div>
      <p class="meta">Proprietary Copyright (Not Reusable). Reference for apothecary restraint, travertine & warm ivory.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#F7F4ED;color:#292425;font-family:Georgia,serif;font-size:13px">Ffern<br>ffern.co<br>(Parchment & Botanicals)</div>
        <span class="badge b-ref">14 · Brand Reference Only</span>
        <p class="title">Ffern Organic Daylight</p>
      </div>
      <p class="meta">Proprietary Copyright (Not Reusable). Reference for warm parchment surface & literary serif rhythm.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#F3E4DE;color:#292425;font-family:Georgia,serif;font-size:13px">Kinfolk Magazine<br>kinfolk.com<br>(Asymmetric Diptychs)</div>
        <span class="badge b-ref">15 · Brand Reference Only</span>
        <p class="title">Kinfolk Portrait Pacing</p>
      </div>
      <p class="meta">Proprietary Copyright (Not Reusable). Reference for asymmetric two-image diptychs & quiet captions.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#E8EEE6;color:#292425;font-family:Georgia,serif;font-size:13px">Augustinus Bader<br>augustinusbader.com<br>(Clinical Luxury Clarity)</div>
        <span class="badge b-ref">16 · Brand Reference Only</span>
        <p class="title">Bader Clinical Authority</p>
      </div>
      <p class="meta">Proprietary Copyright (Not Reusable). Reference for pairing medical credentials with luminous skin.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#F3E4DE;color:#722C46;font-weight:600">AUDITED &amp; REJECTED<br>Third-Party Branded Bottles<br>(Act+Acre, Nécessaire, Curology)</div>
        <span class="badge b-reject">17 · Rejected in Visual Audit</span>
        <p class="title">Branded Cosmetic Stock</p>
      </div>
      <p class="meta">Rejected during visual inspection: visible third-party cosmetic trademarks violate medical authenticity.</p>
    </div>
    <div class="card">
      <div>
        <div class="thumb" style="background:#F3E4DE;color:#722C46;font-weight:600">AUDITED &amp; REMOVED<br>visual-cues/*-512.webp<br>(3D Isometric Cube Clipart)</div>
        <span class="badge b-reject">18 · Removed from V4</span>
        <p class="title">V3 3D Isometric Cube Icons</p>
      </div>
      <p class="meta">Removed from V4 Hero, Concern Explorer & Folio Rail: looked synthetic/AI-generated.</p>
    </div>
  </div>
</body>
</html>`;
}

(async () => {
  const report = {
    timestamp: new Date().toISOString(),
    branch: 'antigravity/aastha-art-direction-v4',
    typographyTreatments: {},
    doctorPortraitCheck: {},
    concernsVerified: [],
    preservedPrototypes: {}
  };

  // 1. Write Contact Sheet HTML & capture screenshot
  const browser = await chromium.launch({ headless: true });

  const sheetPage = await browser.newPage({ viewport: { width: 1440, height: 920 } });
  await sheetPage.goto(BASE_ORIGIN + '/?prototype=art-direction-v4', { waitUntil: 'networkidle' });
  const liveDoctorSrc = await sheetPage.evaluate(() => {
    const img = document.querySelector('.v4-doctor-portrait-img');
    return img ? img.src : '';
  });
  const contactHtml = buildContactSheetHtml(liveDoctorSrc);
  const contactHtmlPath = path.join(OUT_DIR, 'v4-contact-sheet-visual.html');
  fs.writeFileSync(contactHtmlPath, contactHtml, 'utf8');
  await sheetPage.setContent(contactHtml, { waitUntil: 'networkidle' });
  await sheetPage.waitForTimeout(500);
  await sheetPage.screenshot({ path: path.join(OUT_DIR, 'v4-contact-sheet.png'), fullPage: true });
  copyToArtifactDir('v4-contact-sheet.png');
  await sheetPage.close();
  console.log('Captured v4-contact-sheet.png with doctorSrc:', liveDoctorSrc);

  // 2. Capture 3 Typography Treatments on the EXACT same V4 Hero (1440x900)
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

  const treatments = [
    { code: 'A', file: 'v4-typography-A-newsreader.png' },
    { code: 'B', file: 'v4-typography-B-cormorant.png' },
    { code: 'C', file: 'v4-typography-C-instrument.png' }
  ];

  for (const t of treatments) {
    await page.goto(`${V4_URL}&type=${t.code}`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(350);
    await page.screenshot({ path: path.join(OUT_DIR, t.file) });
    copyToArtifactDir(t.file);

    const computed = await page.evaluate(() => {
      const h1 = document.querySelector('#v4-hero-heading');
      const lead = document.querySelector('.v4-cover-lead');
      const h1Style = window.getComputedStyle(h1);
      const leadStyle = window.getComputedStyle(lead);
      return {
        h1FontFamily: h1Style.fontFamily,
        h1FontSize: h1Style.fontSize,
        h1FontWeight: h1Style.fontWeight,
        h1LineHeight: h1Style.lineHeight,
        leadFontFamily: leadStyle.fontFamily,
        leadFontSize: leadStyle.fontSize
      };
    });
    report.typographyTreatments[t.code] = computed;
    console.log(`Captured ${t.file}:`, computed.h1FontFamily);
  }

  // 3. Capture Default V4 Desktop 1440x900 Cover + Doctor Portrait Audit
  await page.goto(`${V4_URL}&type=A`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-cover.png') });
  copyToArtifactDir('v4-desktop-1440x900-cover.png');

  report.doctorPortraitCheck = await page.evaluate(() => {
    const img = document.querySelector('.v4-doctor-portrait-img');
    const st = window.getComputedStyle(img);
    const rect = img.getBoundingClientRect();
    return {
      src: img.getAttribute('src'),
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight,
      renderedWidth: Math.round(rect.width),
      renderedHeight: Math.round(rect.height),
      mixBlendMode: st.mixBlendMode,
      filter: st.filter,
      transform: st.transform
    };
  });
  console.log('Doctor Portrait Check:', report.doctorPortraitCheck);

  // 4. Hero Clinical Lens Switching (Pigment & Hair)
  await page.click('[data-v4-lens-tab="pigment"]');
  await page.waitForTimeout(350);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-cover-lens-pigment.png') });
  copyToArtifactDir('v4-desktop-1440x900-cover-lens-pigment.png');

  await page.click('[data-v4-lens-tab="hair"]');
  await page.waitForTimeout(350);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-cover-lens-hair.png') });
  copyToArtifactDir('v4-desktop-1440x900-cover-lens-hair.png');

  // Reset lens to 01
  await page.click('[data-v4-lens-tab="acne"]');
  await page.waitForTimeout(200);

  // 5. Marquee Transition & Practice Strip
  await page.locator('#v4-marquee').scrollIntoViewIfNeeded();
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-marquee.png') });
  copyToArtifactDir('v4-desktop-1440x900-marquee.png');

  // 6. Interactive Concern Explorer (Spreads 01 to 06)
  await page.locator('#v4-concerns').scrollIntoViewIfNeeded();
  await page.waitForTimeout(300);

  const concernFiles = [
    { idx: 0, file: 'v4-concern-01-acne.png' },
    { idx: 1, file: 'v4-concern-02-pigmentation.png' },
    { idx: 2, file: 'v4-concern-03-hair.png' },
    { idx: 3, file: 'v4-concern-04-calm-skin.png' },
    { idx: 4, file: 'v4-concern-05-laser.png' },
    { idx: 5, file: 'v4-concern-06-aesthetics.png' }
  ];

  for (const c of concernFiles) {
    await page.click(`[data-v4-concern-tab="${c.idx}"]`);
    await page.waitForTimeout(320);
    await page.screenshot({ path: path.join(OUT_DIR, c.file) });
    copyToArtifactDir(c.file);
    const state = await page.evaluate(() => {
      const sec = document.querySelector('[data-v4-concerns]');
      return {
        activeConcern: sec.getAttribute('data-active-concern'),
        bg: window.getComputedStyle(sec).backgroundColor,
        heading: document.querySelector('[data-v4-concern-heading]').textContent.trim(),
        imgSrc: document.querySelector('[data-v4-concern-img]').getAttribute('src')
      };
    });
    report.concernsVerified.push(state);
    console.log(`Captured ${c.file}:`, state.heading, state.bg);
  }

  // 7. Treatment Folio Rail & Jammu Colophon
  await page.locator('#v4-treatments').scrollIntoViewIfNeeded();
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-treatments.png') });
  copyToArtifactDir('v4-desktop-1440x900-treatments.png');

  await page.locator('#v4-colophon').scrollIntoViewIfNeeded();
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x900-colophon.png') });
  copyToArtifactDir('v4-desktop-1440x900-colophon.png');

  // 8. Desktop 1440x1000 Cover + Full Page
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(`${V4_URL}&type=A`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x1000-cover.png') });
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-desktop-1440x1000-full.png'), fullPage: true });
  copyToArtifactDir('v4-desktop-1440x1000-cover.png');
  copyToArtifactDir('v4-desktop-1440x1000-full.png');

  // 9. Mobile 390x844 Cover, Concern Explorer, and Full Page
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${V4_URL}&type=A`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-mobile-390x844-cover.png') });
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-mobile-390x844-full.png'), fullPage: true });
  copyToArtifactDir('v4-mobile-390x844-cover.png');
  copyToArtifactDir('v4-mobile-390x844-full.png');

  await page.locator('#v4-concerns').scrollIntoViewIfNeeded();
  await page.click('[data-v4-concern-pill="1"]');
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(OUT_DIR, 'v4-mobile-390x844-concerns.png') });
  copyToArtifactDir('v4-mobile-390x844-concerns.png');

  await page.close();

  // 10. Reduced Motion Verification (1440x900)
  const rmContext = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    reducedMotion: 'reduce'
  });
  const rmPage = await rmContext.newPage();
  await rmPage.goto(`${V4_URL}&type=A`, { waitUntil: 'networkidle' });
  await rmPage.evaluate(() => document.fonts.ready);
  await rmPage.waitForTimeout(300);
  await rmPage.screenshot({ path: path.join(OUT_DIR, 'v4-reduced-motion.png') });
  copyToArtifactDir('v4-reduced-motion.png');
  await rmContext.close();

  // 11. Record Interaction Demo Video (.webm)
  const videoDir = path.join(OUT_DIR, 'video-tmp');
  fs.mkdirSync(videoDir, { recursive: true });
  const vidContext = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    recordVideo: { dir: videoDir, size: { width: 1440, height: 900 } }
  });
  const vidPage = await vidContext.newPage();
  await vidPage.goto(`${V4_URL}&type=A`, { waitUntil: 'networkidle' });
  await vidPage.waitForTimeout(600);
  await vidPage.click('[data-v4-type-select="B"]');
  await vidPage.waitForTimeout(550);
  await vidPage.click('[data-v4-type-select="C"]');
  await vidPage.waitForTimeout(550);
  await vidPage.click('[data-v4-type-select="A"]');
  await vidPage.waitForTimeout(550);
  await vidPage.click('[data-v4-lens-tab="pigment"]');
  await vidPage.waitForTimeout(600);
  await vidPage.click('[data-v4-lens-tab="hair"]');
  await vidPage.waitForTimeout(600);
  await vidPage.locator('#v4-concerns').scrollIntoViewIfNeeded();
  await vidPage.waitForTimeout(500);
  await vidPage.click('[data-v4-concern-tab="1"]');
  await vidPage.waitForTimeout(600);
  await vidPage.click('[data-v4-concern-tab="3"]');
  await vidPage.waitForTimeout(600);
  await vidPage.click('[data-v4-concern-tab="4"]');
  await vidPage.waitForTimeout(600);
  await vidPage.locator('#v4-treatments').scrollIntoViewIfNeeded();
  await vidPage.waitForTimeout(500);
  await vidPage.click('[data-v4-rail-next]');
  await vidPage.waitForTimeout(600);
  const videoPath = await vidPage.video().path();
  await vidContext.close();
  if (videoPath && fs.existsSync(videoPath)) {
    const destVid = path.join(OUT_DIR, 'v4-interaction-demo.webm');
    fs.copyFileSync(videoPath, destVid);
    copyToArtifactDir('v4-interaction-demo.webm');
    fs.rmSync(videoDir, { recursive: true, force: true });
    console.log('Recorded v4-interaction-demo.webm');
  }

  // 12. Verify Preserved Prototypes
  const checkPage = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const preservedRoutes = [
    { name: 'interactive-v3', url: '/?prototype=interactive-v3', selector: '.v3-editorial-shell' },
    { name: 'living-skin', url: '/?prototype=living-skin', selector: '.lse-shell' },
    { name: 'baseline', url: '/', selector: 'main#main-content' },
    { name: 'direction1', url: '/?prototype=direction1', selector: '.proto-atlas-shell' },
    { name: 'direction2', url: '/?prototype=direction2', selector: '.proto-atelier-shell' }
  ];
  for (const r of preservedRoutes) {
    const resp = await checkPage.goto(BASE_ORIGIN + r.url, { waitUntil: 'domcontentloaded' });
    const hasSel = (await checkPage.locator(r.selector).count()) > 0;
    report.preservedPrototypes[r.name] = {
      status: resp.status(),
      selectorFound: hasSel
    };
  }
  await checkPage.close();
  await browser.close();

  fs.writeFileSync(
    path.join(OUT_DIR, 'v4-verification-report.json'),
    JSON.stringify(report, null, 2),
    'utf8'
  );
  copyToArtifactDir('v4-verification-report.json');
  console.log('Completed V4 capture & verification.');
})();
