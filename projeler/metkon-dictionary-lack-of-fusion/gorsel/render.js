// Metkon #metkondictionary Lack of Fusion: carousel*.html -> vektor PDF'ler + PNG onizlemeler
// Kullanim: node render.js   (once: python3 build.py)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT = path.resolve(HERE, '../teslim');
const NAME = 'metkon-dictionary-lack-of-fusion';
const N = 5;
const PW = 1440 * N;  // panoramik genislik (CSS px)

async function open(browser, file, vw, vh, scale) {
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: scale || 1 });
  await page.goto('file://' + path.join(HERE, file));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  return page;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  // 5 sayfalik PDF: 1440 CSS px = 15 in = 1080 pt
  let page = await open(browser, 'carousel.html', 1440, 1440);
  const fonts = await page.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status));
  console.log('fonts', fonts.join(', '));
  await page.pdf({ path: path.join(OUT, NAME + '.pdf'), width: '1440px', height: '1440px',
                   printBackground: true, preferCSSPageSize: true });
  await page.close();
  // PNG: 2000 x 2000 px
  page = await open(browser, 'carousel.html', 1440, 1440, 2000 / 1440);
  for (let k = 1; k <= N; k++) {
    await page.locator('#kare-' + k).screenshot({ path: path.join(OUT, `${NAME}-${k}.png`) });
  }
  await page.close();
  // Tek sayfalik panoramik PDF (5400 x 1080 pt) + kontrol seridi
  page = await open(browser, 'carousel-panoramik.html', PW, 1440);
  await page.pdf({ path: path.join(OUT, NAME + '-panoramik.pdf'), width: PW + 'px', height: '1440px',
                   printBackground: true, preferCSSPageSize: true });
  await page.close();
  page = await open(browser, 'carousel-panoramik.html', PW, 1440, 1000 / 1440);
  await page.locator('svg').first().screenshot({ path: path.join(OUT, NAME + '-serit.png') });
  await page.close();
  await browser.close();
  console.log('tamam');
})();
