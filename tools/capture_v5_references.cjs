/* Bounded visual autopsy; remote sites are read-only. */
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/playwright');
const out = path.resolve('audit-artifacts/v5-review/comparisons');
fs.mkdirSync(out, {recursive: true});
(async () => {
  const browser = await chromium.launch({headless: true});
  const records = [];
  for (const [name, url] of [
    ['niro', 'https://www.allthingsniro.com/'],
    ['wtf', 'https://www.allthingswtf.com/'],
    ['original-concept', 'https://aastha-editorial-concept-preview.onrender.com/'],
    ['cms-staging', 'https://aastha-editorial-cms-staging.onrender.com/'],
    ['production', 'https://www.aasthaskincentre.in/'],
    ['living-skin', 'http://127.0.0.1:8005/?prototype=living-skin'],
    ['v3', 'http://127.0.0.1:8005/?prototype=interactive-v3'],
    ['v4-A', 'http://127.0.0.1:8005/?prototype=art-direction-v4&type=A'],
    ['v4-B', 'http://127.0.0.1:8005/?prototype=art-direction-v4&type=B'],
    ['v4-C', 'http://127.0.0.1:8005/?prototype=art-direction-v4&type=C'],
  ]) {
    const page = await browser.newPage({viewport:{width:1440,height:900}});
    try {
      const response = await page.goto(url, {waitUntil:'domcontentloaded',timeout:45000});
      await page.waitForTimeout(4500);
      await page.screenshot({path:path.join(out, name+'-desktop.png')});
      const record = {name,url,status:response?.status(), title:await page.title(),robots:response?.headers()['x-robots-tag'], ...await page.evaluate(() => ({headings:[...document.querySelectorAll('h1,h2')].map(e=>e.textContent.trim()).slice(0,16),links:[...document.querySelectorAll('a')].slice(0,25).map(e=>({text:e.innerText.trim(),href:e.getAttribute('href')})), fonts:[...new Set([...document.querySelectorAll('h1,h2,p')].map(e=>getComputedStyle(e).fontFamily))], text:document.body.innerText.slice(0,4000)}))};
      if(name==='niro') {
        const drink=page.getByText('Drink Niro',{exact:false}).first();
        if(await drink.count()) {await drink.click({timeout:4000}).catch(()=>{});await page.waitForTimeout(1200);await page.screenshot({path:path.join(out,'niro-interaction.png')});}
      }
      await page.mouse.wheel(0,800);await page.waitForTimeout(800);
      await page.screenshot({path:path.join(out,name+'-next.png')});
      await page.setViewportSize({width:390,height:844});await page.goto(url,{waitUntil:'domcontentloaded',timeout:25000});await page.waitForTimeout(1500);
      await page.screenshot({path:path.join(out,name+'-mobile.png')});
      records.push(record);console.log(name,record.status,record.title);
    } catch(e) {records.push({name,url,error:e.message});console.log(name,e.message.split('\n')[0]);}
    await page.close();
    fs.writeFileSync(path.join(out,'browser-autopsy.json'),JSON.stringify(records,null,2));
  }
  await browser.close();
})();
