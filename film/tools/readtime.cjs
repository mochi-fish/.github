// 量每行字在画面上留了多久：node tools/readtime.cjs 起秒 止秒 输出.json
const {open}=require('./page.cjs');const fs=require('fs');
(async()=>{const [,,a,b,out]=process.argv;const f=await open({quiet:true});const D=+(process.argv[5]||.1),rows=new Map();
 for(let T=+a;T<+b;T+=D){await f.seek(T);const L=await f.page.evaluate(()=>{const R=[],seen=new Set();const w=document.createTreeWalker(document.getElementById('stage'),NodeFilter.SHOW_TEXT);let n;
   const eff=e=>{let o=1;for(let x=e;x&&x.id!=='stage';x=x.parentElement){const c=getComputedStyle(x);if(c.display==='none'||c.visibility==='hidden')return 0;o*=+c.opacity;if(o<.05)return 0}return o};
   while(n=w.nextNode()){const s=n.data.trim();if(!s)continue;let e=n.parentElement;const r0=e.getBoundingClientRect();if(r0.width<1||r0.height<1)continue;
     for(let p=e.parentElement;p&&p.id!=='stage';p=p.parentElement){const t=(p.textContent||'').replace(/\s+/g,'');const r=p.getBoundingClientRect();if(t.length>46||r.height>r0.height*2.7||r.width<1)break;e=p}
     if(seen.has(e))continue;seen.add(e);const r=e.getBoundingClientRect();const vx=Math.min(1920,r.right)-Math.max(0,r.left),vy=Math.min(1080,r.bottom)-Math.max(0,r.top);if(vx<r.width*.7||vy<r.height*.7)continue;
     let o=0;const kids=[...e.querySelectorAll('*')].filter(k=>k.childNodes.length&&[...k.childNodes].some(c=>c.nodeType===3&&c.data.trim()));o=kids.length?kids.map(eff).sort((a,b)=>a-b)[Math.floor(kids.length*.3)]:eff(e);if(o<.55)continue;
     R.push([(e.textContent||'').replace(/\s+/g,' ').trim().slice(0,150),Math.round(r0.height),e.closest('[data-scene]')?.dataset.scene||e.closest('[id]')?.id||''])}return R});
   for(const [t,h,s] of L){if(h<15)continue;const k=t+'|'+s;const x=rows.get(k)||{t,s,h,a:T,b:T,n:0};x.b=T;x.n++;x.h=Math.max(x.h,h);rows.set(k,x)}}
 fs.writeFileSync(out,JSON.stringify([...rows.values()]));await f.close()})().catch(e=>{console.error(e);process.exit(1)});
