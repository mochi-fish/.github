import { openMap } from './tools/vclock.mjs';
for (const [h,now] of [['A','2026-12-12T12:00:00+08:00'],['B','2026-12-12T22:40:00+08:00']]) {
const m=await openMap(`out/map-hook${h}.html`,{q:'',scale:1,start:Date.parse(now)}); const p=m.page; await m.frames(120,60); await p.keyboard.press('p'); await m.frames(7*60,60);
const r=await p.evaluate(()=>{const S=window.__STAR; S.ringMode='day'; const D=86400000; return {ab:S.absences.map(a=>[S.rAt(a.from),S.rAt(a.to)]), r:[10,18,19,20,21,22,23].map(d=>[d,+S.rAt(S.T0+(d-1)*D).toFixed(4)]), nodes:S.nodes.filter(n=>n.x!=null).map(n=>[n.kind,n.text.slice(0,16),+n.x.toFixed(4),+n.y.toFixed(4),+Math.hypot(n.x,n.y).toFixed(3)]).filter(n=>n[0]=='belief'||/去哪|请假|管我/.test(n[1]))}});
console.log(h,JSON.stringify(r.ab),JSON.stringify(r.r)); for(const n of r.nodes.sort((a,b)=>a[4]-b[4])) if(h==='A'||n[4]>.8) console.log(n.join(' '));
if(h==='B'){ await p.evaluate(()=>window.__STAR.look(-.10,.06,.72)); await m.frames(5,60); await p.screenshot({path:'stills/wideB.jpg',type:'jpeg',quality:92}); }
await m.close(); }
