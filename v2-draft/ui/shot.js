// node shot.js in.html out.png w h [scale]
const {chromium}=require('playwright');(async()=>{const [,,i,o,w,h,s]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:+(s||2)});
await p.goto('file://'+require('path').resolve(i),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o,omitBackground:true});await b.close()})()
