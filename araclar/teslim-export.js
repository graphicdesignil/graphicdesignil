// Kullanım: node araclar/teslim-export.js <html mutlak yol> <çıktı yolu, uzantısız> <genişlik> <yükseklik>
// 4x çözünürlükte PNG ve vektörel PDF üretir. PNG daha sonra kalite 95 JPEG yapılır.
const {chromium}=require('playwright');
const [,,src,out,w,h]=process.argv;
(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:4});
await p.goto('file://'+src);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
await p.screenshot({path:out+'.png'});
await p.pdf({path:out+'.pdf',width:w+'px',height:h+'px',printBackground:true,pageRanges:'1'});
await b.close()})();
