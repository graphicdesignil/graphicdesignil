// Metkon Yeni Yil 2027: carousel.html -> vektor PDF (4 sayfa, 1080x1080 pt) + PNG onizlemeler
// Kullanim: node render.js   (once: python3 build.py)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT = path.resolve(HERE, '../teslim');
const NAME = 'metkon-yeni-yil-2027';
const url = 'file://' + path.join(HERE, 'carousel.html');

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  // PDF: 1440 CSS px = 15 in = 1080 pt
  let page = await browser.newPage({ viewport: { width: 1440, height: 1440 } });
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  const ok = await page.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status));
  console.log('fonts', ok.join(', '));
  await page.pdf({ path: path.join(OUT, NAME + '.pdf'), width: '1440px', height: '1440px',
                   printBackground: true, preferCSSPageSize: true });
  await page.close();

  // PNG: 2000 x 2000 px
  page = await browser.newPage({ viewport: { width: 1440, height: 1440 }, deviceScaleFactor: 2000 / 1440 });
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  for (let k = 1; k <= 4; k++) {
    await page.locator('#kare-' + k).screenshot({ path: path.join(OUT, `${NAME}-${k}.png`) });
  }
  await page.close();

  // Tek sayfalik panoramik PDF (4320 x 1080 pt = 5760 x 1440 CSS px) + kontrol seridi
  const panoUrl = 'file://' + path.join(HERE, 'carousel-panoramik.html');
  page = await browser.newPage({ viewport: { width: 5760, height: 1440 } });
  await page.goto(panoUrl);
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(OUT, NAME + '-panoramik.pdf'), width: '5760px', height: '1440px',
                   printBackground: true, preferCSSPageSize: true });
  await page.close();
  page = await browser.newPage({ viewport: { width: 5760, height: 1440 }, deviceScaleFactor: 1000 / 1440 });
  await page.goto(panoUrl);
  await page.evaluate(() => document.fonts.ready);
  await page.locator('svg').screenshot({ path: path.join(OUT, NAME + '-serit.png') });
  await browser.close();
  console.log('tamam');
})();
