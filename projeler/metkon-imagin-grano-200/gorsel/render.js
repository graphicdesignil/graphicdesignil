// Metkon blog trends 2027: carousel.html -> 5 sayfalik vektor PDF + 2000 px PNG'ler + onizleme
// Kullanim: node render.js   (once: python3 build.py)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT = path.resolve(HERE, '../teslim');
const NAME = 'metkon-imagin-grano-200';
const N = 5;

async function open(browser, vw, vh, scale) {
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: scale || 1 });
  await page.goto('file://' + path.join(HERE, 'carousel.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(800);
  return page;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  let page = await open(browser, 1440, 1440);
  const fonts = await page.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status));
  console.log('fonts', fonts.join(', '));
  // 1440 CSS px = 15 in = 1080 pt
  await page.pdf({ path: path.join(OUT, NAME + '.pdf'), width: '1440px', height: '1440px',
                   printBackground: true, preferCSSPageSize: true });
  await page.close();
  page = await open(browser, 1440, 1440, 2000 / 1440);
  for (let k = 1; k <= N; k++) {
    await page.locator('#kare-' + k).screenshot({ path: path.join(OUT, `${NAME}-${k}.png`) });
  }
  await page.close();
  await browser.close();
  console.log('tamam');
})();
