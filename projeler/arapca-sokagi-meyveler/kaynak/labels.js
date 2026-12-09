const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:2000},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/labels.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
for(const id of ['karpuz','limon','armut','ananas','kiraz','muz','cilek','portakal','elma'])
 await p.locator('#'+id).screenshot({path:`lab_${id}.png`,omitBackground:true});
await p.screenshot({path:'labels_all.png',fullPage:true});await b.close();})();
