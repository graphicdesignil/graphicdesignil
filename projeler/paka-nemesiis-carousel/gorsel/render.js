const { chromium } = require('playwright');
(async () => {
  const dir = '/home/user/graphicdesignil/projeler/paka-nemesiis-carousel';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + dir + '/gorsel/slaytlar.html');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  // taşma kontrolü: metin öğeleri 64 px güvenli alan içinde mi
  const issues = await p.evaluate(() => {
    const out = [];
    document.querySelectorAll('.slide').forEach((s, i) => {
      const sr = s.getBoundingClientRect();
      s.querySelectorAll('.pill,.pageno,h1,h2,.body,.cve,.cvss,.step p,.swipe,.mailbtn,.logo-s,.logo-b,.date,.t').forEach(e => {
        const r = e.getBoundingClientRect();
        const l = r.left - sr.left, t = r.top - sr.top, rr = sr.right - r.right, bb = sr.bottom - r.bottom;
        if (l < 64 || t < 64 || rr < 64 || bb < 64) out.push(`S${i+1} ${e.className||e.tagName} l${l|0} t${t|0} r${rr|0} b${bb|0}`);
      });
      out.push(`S${i+1} boxes: ` + [...s.querySelectorAll('h2,.body,.steps,.cards,.mailbtn,.logo-s,.score')].map(e=>{const r=e.getBoundingClientRect();return `${e.className||e.tagName}:${(r.top-sr.top)|0}-${(r.bottom-sr.top)|0}`}).join(' '));
    });
    return out;
  });
  console.log(issues.join('\n'));
  const n = await p.locator('.slide').count();
  for (let i = 0; i < n; i++) {
    await p.locator('.slide').nth(i).screenshot({ path: `${dir}/teslim/paka-nemesiis-0${i+1}.png` });
  }
  await b.close();
})();
