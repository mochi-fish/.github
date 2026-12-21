# 片子引擎速查（写镜头前必读）

工作目录 `/tmp/claude-0/s/289075798705/scratchpad/film`。画面 1920×1080 坐标，60 帧，**一切只由时间决定**：禁止 Date.now / Math.random / requestAnimationFrame / CSS 动画 / setTimeout；GSAP 的 onUpdate/onStart 等回调不会触发，要逐帧算就用 `ctx.draw((t,T)=>…)`；随机一律用 `hash(n)`、`rng(seed)`、`noise1(x,seed)`。

## 一个镜头 = 一个文件 `src/scenes/<id>.js`
```js
import { scene, W, H, gsap, clamp, lerp, smooth, hash, rng, noise1, CUT, img } from '../core/film.js';
import { Puppet } from '../core/puppet.js';
import { Chat, Clapper, Page, Fold, tailWipe } from '../core/props.js';
import { camera, layer, split, pop, slam, type, dust, shatter, shader, DEEP, isoCube } from '../core/fx.js';
scene({ id:'xxx', ...CUT.xxx, bg:'#E6EDF5', build(ctx){ const { tl, el } = ctx; const a = ctx.vo('x1'); … } });
```
- 时间都是**镜头内秒**（0=镜头开始）。`CUT.xxx` 由配音长度算出来，别写死总长，用 `ctx.dur`。
- 台词时刻：`const v = ctx.vo('x1')` → `v.t` 开口、`v.tEnd` 说完、`v.words[i].t/.tEnd/.c` 每个字。**所有动作都挂在字上**（比如第 3 个字蹦出来时东西砸下），不要写绝对秒数。换了配音会自动跟着走。
- `ctx.tl` 是镜头时间线：`tl.to(目标,{…},时刻)`、`tl.fromTo(…, {immediateRender:false})`。缓动：`snap`(极快到位) `whip`(甩) `settle`(轻过冲) `slam`(加速砸) `float`，以及 GSAP 全部自带的。已装 MorphSVG、DrawSVG、MotionPath、CustomWiggle。
- `el('div.abs.round',{left:100,top:80,fontSize:90,color:'#fff'}, 父=ctx.root, 'HTML')` 建元素（数字自动 px）。`ctx.svg('<svg…>',{left:'0px'},父)`。`ctx.canvas(x,y,w,h,父,清晰度)` → `{cv,g,clear()}`，在 `ctx.draw` 里先 `clear()` 再画。
- 字体类：`.round`(圆体标题 900) `.sans`(正文) `.serif`(宋体 900) `.hand`(手写) `.mono` `.brand`(英文字标)。颜色变量见 `src/base.css`。
- `ctx.hit(t,{shake:20,zoom:.04,ca:6,flash:.3})` 冲击：震屏+推镜+色散+闪白。`ctx.mb(t0,t1,6,.6)` 这段开真运动模糊（渲染慢 6 倍，只给甩镜的零点几秒）。
- 后期参数可以直接做动画：`tl.to(ctx.post,{bloom:.4,vignette:.3},t)`。可用：exposure flash fade fadeColor bloom ca vignette shake dx dy rot zoom zoomBlur dirBlur dirAngle glitch sat contrast warm ripple scan invert。
- `ctx.plate('名',t,[要藏的对象])` 登记一张静帧（给碎玻璃/化沙当贴图），返回图片或 null；登记后运行 `node tools/plates.cjs /src/main.js 名` 拍下来。时间变了要重拍。
- 音效 `ctx.sfx('whoosh',t,{gain:-3,pan:.3,rate:1.1,align:'peak',dur:1,loop:true,fo:.2,wet:.3,lp:900})`；转场呼啸一律 `align:'peak'` 对准切点。名字见 `audio/sfx.json`：clap swish(_2 _3) whoosh(_2 _3) whooshbig(_2) slam(_2 _3) crack(_2) shatter(_2) page(_2 _3) rip crumple pen splash(_2) emerge bubbles(_2) meow(_2 _3) purr rewind tapestop scratch glitch(_2 _3) error gate(_2) unlock(_2) shimmer(_2) ding(_2) sand notify(_2) suitcase run servo(_2) slap(_2) blip(_2 _3) river underwater night crowd machine riser subdrop key(随机单键) enter thud stamp snap(_2 _3 _4) bonk sub kick boom msgin msgout msgbad ok eye tick tock rise1 rise2 rise3 collapse hum ring。

## 她 `new Puppet(ctx,{pose,face,x,y,h,flip,seed,parent,z,talk,speaker})`
- (x,y)=脚底中心，h=整张图边长（人占约 87%）。默认会自己呼吸、眨眼、摆尾、**对口型**（全片时间轴上 speaker==='her' 的台词）。不想动嘴 `talk:false`。
- 姿势：idle refuse(伸手挡) back(背对坐) walk(提灯) write(伏案) fold(坐着折方块) leap(飞扑) swimdown(向下潜) swim(侧游，朝左) dance crossed(抱臂) point(指向画面左) sign(举牌) reach(伸手够) sleep(趴睡) tailswing(甩尾) mochi(抱抱枕) tv(坐地看) crouch(蹲) hold(抱着大橘猫)。`p.pose(t,'refuse',{pop:1.2,face:'no'})` 带挤压切换；连着切就是动画。
- 表情：neutral soft smile happy cat smug no annoyed angry sulk surprise shock sad cry empty polite sleepy sleep focus shy sparkle deadpan awkward。`p.face(t,'smug')`。**empty/polite 没有眼睛高光=不认得你**，别乱用。
- 可动画 `p.p`：x y rot sx sy op lean head headX headY tail tailAmp ear scale yaw(脸朝向-1..1) pitch。`p.fx`：tr/tg/tb 染色，fr/fg/fb/fa 填充，rr/rg/rb/ra/rx/ry 边缘光，or/og/ob/oa/ow 描边（贴纸感用 oa:1,ow:11），sat 饱和度，diss 溶解。
- `p.swing(t,力)` 甩一下头发尾巴；`p.squash(t,力)`；`p.nod(t)`；`p.blink(t)`；`p.stare(t0,t1)` 不许眨眼。
- 猫「麻薯」也是它：pose `catsit` `catwalk`(朝右) `catflop`(躺平)，`talk:false`。

## 特效 fx.js
- `const cam=camera(ctx)` → 东西放进 `cam.el`，动画 `cam.p {cx,cy,z,r}` 推拉摇。
- `split(元素)` 拆字；`pop(ctx,字们,t,{from:'up|down|left|right|scale|rot|big',stagger,dur})`；`slam(ctx,元素,t,{from:3,shake,rot})` 巨字砸下；`type(ctx,元素,t,{cps,times,sfx:'key',caret:{color}})` 打字。
- `const L=layer(ctx,{z,parent,blend,res})`：`L.burst(t,x,y,{n,ang,spread,spd,colors,shape,size,grav,life,spark})` 形状 circle square rect tri shard star rice bubble drop ring heart soft；`L.ring` 扩散环；`L.impact` 漫画打击星；`L.lines(t0,t1,x,y)` 集中线；`L.poof` 烟团；`L.ambient({n,dir,size,shape,colors})` 持续漂浮；`L.add((g,t)=>…)` 自己画（这一刻没东西可画就 `return 0`，省渲染）。
- **省渲染**：被完全盖住的层要 `tl.set(层,{autoAlpha:0},t)` 藏起来（藏了的人物、画布自动不画）；大面积 `filter`/`mix-blend-mode`/超大 `box-shadow` 很贵，少叠。
- `shatter(ctx,{src:图,t,crack,mode:'out|fall|suck',cx,cy})` 碎玻璃；`dust(ctx,{src,t,dur,order,wind})` 化沙。
- `shader(ctx,frag,{uni:t=>({…})})`；`DEEP` 是现成的深海（depth 0→1 越潜越黑，rays 光柱，cst 焦散，sun 位置，scroll 滚动）。
- `isoCube(g,x,y,边长,{label,glow})` 蓝色记忆方块。
- `Chat` 聊天窗（skin warm/cold/night/paper；`pre` 旧消息 `say(t,'me|her|other',字,{times,cps,name,color})` `type` `send` `dots` `meter`）；`Page` 剧本纸（show typeLine strike toss）；`Clapper` 场记板；`Fold` 三维纸带折成方块（动画 `f.p.f` 0→1）；`tailWipe` 尾巴扫过转场。

## 看效果
- `node tools/sheet.cjs --m /src/main.js --scenes xxx --n 16 --t0 … --t1 … --cols 4 --w 480 --out out/_t/xxx.jpg`（时间是**全片秒**，不是镜头内）→ 用 Read 打开看。`--at 3.2,4.5` 指定时刻。
- `node tools/one.cjs /src/main.js T out/_t/x.png 1` 单帧全尺寸（不带后期）。
- 单镜头连续动态：`node tools/render.cjs --m /src/main.js --scenes xxx --t0 a --t1 b --fps 30 --scale 0.5 --workers 1 --out out/_t/xxx.mp4`，再用 ffmpeg 抽连拍检查。
