// Kullanım: node render.js   (çıktı: ../../teslim/v2/paka-nemesiis-0N.png, 1080×1350, DSF 1)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const src = __dirname;
  const out = path.resolve(src, '../../teslim/v2');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + src + '/slaytlar.html');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  const report = await p.evaluate(() => [...document.querySelectorAll('.slide')].map((s, i) => {
    const sr = s.getBoundingClientRect();
    const box = e => { const r = e.getBoundingClientRect(); return `${(r.left-sr.left)|0},${(r.top-sr.top)|0}-${(r.right-sr.left)|0},${(r.bottom-sr.top)|0}`; };
    return `S${i+1} h1:${box(s.querySelector('h1'))} logo:${box(s.querySelector('.logo'))} nav:${box(s.querySelector('.nav'))}` +
      [...s.querySelectorAll('.sub,.glass')].map(e => ` ${e.className.split(' ')[0]}:${box(e)}`).join('');
  }));
  console.log(report.join('\n'));
  const n = await p.locator('.slide').count();
  for (let i = 0; i < n; i++)
    await p.locator('.slide').nth(i).screenshot({ path: `${out}/paka-nemesiis-0${i+1}.png` });
  await b.close();
})();
