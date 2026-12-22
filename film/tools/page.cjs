const {chromium}=require('playwright');const {serve}=require('./serve.cjs');const {take}=require('./gate.cjs');
exports.open=async({mod='/src/main.js',scale=1,scenes='',quiet=false,extra=''}={})=>{
  const free=await take();const srv=await serve();const b=await chromium.launch({args:[...(process.env.GLARGS?process.env.GLARGS.split(' '):['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']),'--force-color-profile=srgb','--disable-lcd-text','--font-render-hinting=none']});
  const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:scale});
  p.on('console',m=>{const t=m.text();if(!quiet&&!/GPU stall|swiftshader/i.test(t))console.error('[页面]',t)});p.on('requestfailed',r=>console.error('[缺文件]',r.url()));p.on('response',r=>{if(r.status()>=400&&!/vo\.json|plates\/index\.json/.test(r.url()))console.error('[HTTP '+r.status()+']',r.url())});
  await p.goto(`http://127.0.0.1:${srv.port}/?m=${encodeURIComponent(mod)}&scenes=${scenes}${extra}`);
  await p.waitForFunction(()=>window.__ready||window.__err,null,{timeout:90000});const e=await p.evaluate(()=>window.__err);if(e){await b.close();srv.close();free();throw new Error('页面出错: '+e)}
  return {p,page:p,b,seek:T=>p.evaluate(T=>window.__film.seek(T),T),meta:()=>p.evaluate(()=>window.__film.meta()),shot:()=>p.screenshot({type:'png',animations:'allow',caret:'initial',scale:'device'}),err:()=>p.evaluate(()=>window.__err),close:async()=>{await b.close();srv.close();free()}};
};
