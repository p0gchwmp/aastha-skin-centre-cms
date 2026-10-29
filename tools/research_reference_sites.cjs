const { chromium } = require('C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const path = require('path');
const fs = require('fs');

const OUT_DIR = path.resolve(__dirname, '../audit-artifacts/references');
fs.mkdirSync(OUT_DIR, { recursive: true });

const SITES = [
  { id: 'aastha-cms-local', name: 'Aastha Local CMS (Baseline)', url: 'http://127.0.0.1:8001/' },
  { id: 'aastha-concept', name: 'Aastha Editorial Concept', url: 'https://aastha-editorial-concept-preview.onrender.com/' },
  { id: 'niro', name: 'NIRO', url: 'https://www.allthingsniro.com/' },
  { id: 'wtf', name: 'WTF (allthingswtf)', url: 'https://www.allthingswtf.com/' },
  { id: 'obys', name: 'Obys Agency', url: 'https://obys.agency/' },
  { id: 'rejouice', name: 'REJOUICE', url: 'https://www.rejouice.com/' },
  { id: 'ffern', name: 'Ffern', url: 'https://ffern.co/' },
  { id: 'aesop', name: 'Aesop', url: 'https://www.aesop.com/' },
  { id: 'kinfolk', name: 'Kinfolk', url: 'https://www.kinfolk.com/' },
  { id: 'gentlewoman', name: 'The Gentlewoman', url: 'https://thegentlewoman.co.uk/' },
  { id: 'typology', name: 'Typology', url: 'https://www.typology.com/' },
  { id: 'augustinus-bader', name: 'Augustinus Bader', url: 'https://augustinusbader.com/' }
];

async function inspectSite(browser, site) {
  const result = {
    id: site.id,
    name: site.name,
    url: site.url,
    reachable: false,
    status: null,
    finalUrl: null,
    title: null,
    desktopOpening: null,
    desktopScrolled: null,
    mobileOpening: null,
    telemetry: null,
    error: null
  };

  // Desktop inspection
  const dtContext = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
  });
  const page = await dtContext.newPage();

  try {
    const resp = await page.goto(site.url, { waitUntil: 'domcontentloaded', timeout: 25000 });
    result.status = resp ? resp.status() : null;
    result.finalUrl = page.url();
    await page.waitForTimeout(3500); // allow hero animations / preloaders to settle
    result.reachable = true;
    result.title = await page.title();

    const dtOpenPath = `audit-artifacts/references/${site.id}-desktop-opening.png`;
    await page.screenshot({ path: path.resolve(__dirname, '..', dtOpenPath), fullPage: false });
    result.desktopOpening = dtOpenPath;

    // Gather DOM & style telemetry
    result.telemetry = await page.evaluate(() => {
      const bodyStyle = window.getComputedStyle(document.body);
      const h1 = document.querySelector('h1');
      const h1Style = h1 ? window.getComputedStyle(h1) : null;
      const canvases = document.querySelectorAll('canvas').length;
      const videos = document.querySelectorAll('video').length;
      const svgs = document.querySelectorAll('svg').length;
      const sections = document.querySelectorAll('section, main > div, article').length;
      const navLinks = Array.from(document.querySelectorAll('nav a, header a')).slice(0, 8).map(a => a.textContent.trim()).filter(Boolean);
      const headings = Array.from(document.querySelectorAll('h1, h2, h3')).slice(0, 8).map(h => ({
        tag: h.tagName,
        text: h.textContent.trim().replace(/\s+/g, ' ').slice(0, 90),
        font: window.getComputedStyle(h).fontFamily,
        size: window.getComputedStyle(h).fontSize
      }));
      return {
        bodyBg: bodyStyle.backgroundColor,
        bodyColor: bodyStyle.color,
        bodyFont: bodyStyle.fontFamily,
        h1Text: h1 ? h1.textContent.trim().replace(/\s+/g, ' ').slice(0, 100) : null,
        h1Font: h1Style ? h1Style.fontFamily : null,
        h1Size: h1Style ? h1Style.fontSize : null,
        canvases,
        videos,
        svgs,
        sections,
        navLinks,
        headings,
        scrollHeight: document.documentElement.scrollHeight
      };
    });

    // Scroll down to inspect scroll choreography / mid-page composition
    await page.evaluate(() => window.scrollBy({ top: 900, behavior: 'instant' }));
    await page.waitForTimeout(1500);
    const dtScrollPath = `audit-artifacts/references/${site.id}-desktop-scrolled.png`;
    await page.screenshot({ path: path.resolve(__dirname, '..', dtScrollPath), fullPage: false });
    result.desktopScrolled = dtScrollPath;
  } catch (err) {
    result.error = err.message;
  } finally {
    await dtContext.close();
  }

  // Mobile inspection
  if (result.reachable) {
    const mbContext = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
      deviceScaleFactor: 2,
      userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
    });
    const mbPage = await mbContext.newPage();
    try {
      await mbPage.goto(site.url, { waitUntil: 'domcontentloaded', timeout: 20000 });
      await mbPage.waitForTimeout(2500);
      const mbOpenPath = `audit-artifacts/references/${site.id}-mobile-opening.png`;
      await mbPage.screenshot({ path: path.resolve(__dirname, '..', mbOpenPath), fullPage: false });
      result.mobileOpening = mbOpenPath;
    } catch (err) {
      result.mobileError = err.message;
    } finally {
      await mbContext.close();
    }
  }

  console.log(`[DONE] ${site.name}: reachable=${result.reachable}, status=${result.status}, title=${result.title || result.error}`);
  return result;
}

async function main() {
  const browser = await chromium.launch();
  const results = [];
  const batchSize = 4;
  for (let i = 0; i < SITES.length; i += batchSize) {
    const batch = SITES.slice(i, i + batchSize);
    const batchResults = await Promise.all(batch.map(s => inspectSite(browser, s)));
    results.push(...batchResults);
  }
  await browser.close();
  const outJson = path.join(OUT_DIR, 'reference-telemetry.json');
  fs.writeFileSync(outJson, JSON.stringify(results, null, 2));
  console.log(`Saved telemetry to ${outJson}`);
}

main().catch(console.error);
