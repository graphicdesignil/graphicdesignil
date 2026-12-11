// Metkon Yeni Yil 2027: carousel*.html -> vektor PDF'ler + PNG onizlemeler (A ve B varyantlari)
// Kullanim: node render.js   (once: python3 build.py)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT = path.resolve(HERE, '../teslim');
const BASE = 'metkon-yeni-yil-2027';

async function open(browser, file, vw, vh, scale) {
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: scale || 1 });
  await page.goto('file://' + path.join(HERE, file));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => [...document.images].every(i => i.complete) &&
    [...document.querySelectorAll('image')].length >= 0);
  await page.waitForTimeout(300);
  return page;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  // VARYANT=A veya VARYANT=B ile tek varyant uretilebilir
  const sec = { A: [''], B: ['-B'] }[process.env.VARYANT] || [''];  // varsayilan: yalnizca A (B seti kaldirildi)
  for (const ek of sec) {
    const NAME = BASE + ek;
    // 4 sayfalik PDF: 1440 CSS px = 15 in = 1080 pt
    let page = await open(browser, `carousel${ek}.html`, 1440, 1440);
    const fonts = await page.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status));
    console.log(NAME, 'fonts', fonts.join(', '));
    await page.pdf({ path: path.join(OUT, NAME + '.pdf'), width: '1440px', height: '1440px',
                     printBackground: true, preferCSSPageSize: true });
    await page.close();
    // PNG: 2000 x 2000 px
    page = await open(browser, `carousel${ek}.html`, 1440, 1440, 2000 / 1440);
    for (let k = 1; k <= 4; k++) {
      await page.locator('#kare-' + k).screenshot({ path: path.join(OUT, `${NAME}-${k}.png`) });
    }
    await page.close();
    // Tek sayfalik panoramik PDF (4320 x 1080 pt = 5760 x 1440 CSS px) + kontrol seridi
    page = await open(browser, `carousel${ek}-panoramik.html`, 5760, 1440);
    await page.pdf({ path: path.join(OUT, NAME + '-panoramik.pdf'), width: '5760px', height: '1440px',
                     printBackground: true, preferCSSPageSize: true });
    await page.close();
    page = await open(browser, `carousel${ek}-panoramik.html`, 5760, 1440, 1000 / 1440);
    await page.locator('svg').first().screenshot({ path: path.join(OUT, NAME + '-serit.png') });
    await page.close();
  }
  await browser.close();
  console.log('tamam');
})();
