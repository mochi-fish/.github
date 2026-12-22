const {chromium}=require('playwright');const {serve}=require('./serve.cjs');const {take}=require('./gate.cjs');
exports.open=async({mod='/src/main.js',scale=1,scenes='',quiet=false,extra=''}={})=>{
  const free=await take();const srv=await serve();const b=await chromium.launch({args:[...(process.env.GLARGS?process.env.GLARGS.split(' '):['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']),'--force-color-profile=srgb','--disable-lcd-text','--font-render-hinting=none']});
  const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:scale});
  p.on('console',m=>{const t=m.text();if(!quiet&&!/GPU stall|swiftshader/i.test(t))console.error('[页面]',t)});p.on('requestfailed',r=>console.error('[缺文件]',r.url()));p.on('response',r=>{if(r.status()>=400&&!/vo\.json|plates\/index\.json/.test(r.url()))console.error('[HTTP '+r.status()+']',r.url())});
  await p.goto(`http://127.0.0.1:${srv.port}/?m=${encodeURIComponent(mod)}&scenes=${scenes}${extra}`);
  await p.waitForFunction(()=>window.__ready||window.__err,null,{timeout:90000});const e=await p.evaluate(()=>window.__err);if(e){await b.close();srv.close();free();throw new Error('页面出错: '+e)}
  const cdp=await p.context().newCDPSession(p);await cdp.send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:scale,mobile:false});
  const shot=async()=>Buffer.from((await cdp.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true,captureBeyondViewport:false,clip:{x:0,y:0,width:1920,height:1080,scale:1}})).data,'base64'),seek=T=>p.evaluate(T=>window.__film.seek(T),T),layer=m=>p.evaluate(m=>window.__film.layer(m),m);
  // 画面要被震动、模糊、色散的那些帧，字幕和界面另拍一张透明的，后期里等几何和模糊做完再叠上去；调色、泛光、颗粒照旧一起过
  const moved=P=>P.shake>.05||Math.abs(P.dx)>.01||Math.abs(P.dy)>.01||Math.abs(P.rot)>1e-4||Math.abs(P.zoom-1)>1e-5||P.ripple>1e-3||P.glitch>1e-3||P.zoomBlur>1e-3||P.dirBlur>.3||P.ca>.05;
  const frame=async(T,{mb=true,split=null,fps=60}={})=>{const r=await seek(T),sp=split??(r.ui&&moved(r.post)),shots=[];if(sp)await layer('base');if(r.mb&&mb){const[n,sh]=r.mb;for(let k=0;k<n;k++){await seek(T+((k+.5)/n-.5)*sh/fps);shots.push(await shot())}}else shots.push(await shot());if(sp){if(r.mb&&mb)await seek(T);await cdp.send('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});await layer('ui');shots.push(await shot());await layer('all');await cdp.send('Emulation.setDefaultBackgroundColorOverride')}return{post:r.post,shots,ui:sp?1:0}};
  /** 打包成 post.py 吃的一帧 */const u32=n=>{const b=Buffer.alloc(4);b.writeUInt32LE(n);return b},pack=(h,r)=>{const j=Buffer.from(JSON.stringify({...h,post:r.post,n:r.shots.length-r.ui,ui:r.ui}));return Buffer.concat([u32(j.length),j,...r.shots.flatMap(b=>[u32(b.length),b])])};
  return {p,page:p,b,frame,pack,layer,seek,meta:()=>p.evaluate(()=>window.__film.meta()),shot,err:()=>p.evaluate(()=>window.__err),close:async()=>{await b.close();srv.close();free()}};
};
