# 片子引擎速查（写镜头前必读）

工作目录 `film`。画面 1920×1080 坐标、60 帧。**一切只由时间决定**：禁止 Date.now / Math.random / requestAnimationFrame / setTimeout / CSS 动画；GSAP 的 onUpdate/onStart/call 不会触发，要逐帧算就用 `ctx.draw((t,T)=>…)`；随机一律 `hash(n)`、`rng(seed)`、`noise1(x,seed)`。
分镜在 `script/FINAL.md`（总规矩 + 交接表 + 你那场）。质量标杆是 `src/scenes/b01.js`、`src/scenes/b02.js`，先看它们怎么写。

## 一场 = 一个文件 `src/scenes/<id>.js`
```js
import { scene, W, H, gsap, clamp, lerp, smooth, hash, rng, noise1, CUT, img } from '../core/film.js';
import { Puppet } from '../core/puppet.js';
import { camera, layer, split, pop, slam, type, dust, shatter, shader, DEEP, isoCube } from '../core/fx.js';
import { gold, goldLine, goldPanel, goldStars, GOLD } from '../core/gold.js';
import { crayon, crayonLine, scribble, loop } from '../core/crayon.js';
import { bubble, repoCard, leapOn, pushRight, faceShot, closeUp, spot, light, footShadow, tickRing, typeBar, stripTex, drawStrip, filmFrames, slant, slash, drawTail, drawLock, pokeHand } from '../core/kit.js';
import { drawRing, repoTag, RING } from '../core/hud.js';
scene({ id:'b03', ...CUT.b03, bg:'#fff', build(ctx){ const { tl, el, dur } = ctx, B = ctx.b; … } });
```
**时间**：全是镜头内秒（0=这场开始）。节拍一律 `B('skip')`（表在 `src/core/beats.js`，`node tools/beats.cjs b03` 打印）；逐字时刻 `python3 tools/lines.py b03`，或 `const v = ctx.vo('b03a')` → `v.t v.tEnd v.words[i].t/.tEnd/.c`。写成 `B('skip') - .1` 这种相对量，**别写死秒数**。节拍不够用就用相邻节拍加减；真觉得某个节拍不对，在交付说明里写，别改 beats.js。
**`ctx.tl`**：`tl.to(目标,{…},时刻)`、`tl.fromTo(目标,{从},{到, immediateRender:false},时刻)`。同一属性在后面还有动画时，后面的 fromTo 一定写 `immediateRender:false`，否则开场就跳到错的位置。缓动 `snap`(极快到位) `whip`(甩) `settle`(轻过冲) `slam`(加速砸) `float` 和 GSAP 自带的。已装 MorphSVG、DrawSVG、MotionPath、CustomWiggle。
**建东西**：`el('div.abs.round',{left:100,top:80,fontSize:90,color:'#fff'},父=ctx.root,'HTML')`（数字自动 px）；`ctx.svg('<svg…>',{left:'0px'},父)`；`ctx.canvas(x,y,w,h,父,清晰度)` → `{cv,g,clear()}`，在 `ctx.draw` 里先 `clear()` 再画。字体类 `.round` `.sans` `.serif` `.mono` `.brand` `.hand`；Canvas 里字体名 `Sans Song Mono Round Cinzel`。字库只有 GB2312 常用字。
**镜头**：`const cam=camera(ctx,{zoom})` → 东西放进 `cam.el`，补间 `cam.p {cx,cy,z,r}`（看向哪、放大、旋转）。多层视差：按 `(cam.p.cx-960)*(1-d)` 平移，见 `sets.js` 的 seaStage。
**后期**：`tl.to(ctx.post,{bloom:.4},t)`，可用 exposure flash fade fadeColor bloom ca vignette shake dx dy rot zoom zoomBlur dirBlur dirAngle glitch sat contrast warm ripple scan invert。`ctx.hit(t,{shake:20,zoom:.04,ca:6})` 冲击。`ctx.mb(t0,t1,6,.6)` 真运动模糊（只给 ≤.35 秒的快动作，渲染慢 6 倍）。
**静帧**：`ctx.plate('b07_end',t,[要藏的])` 登记一张静帧并返回图片（还没拍是 null，要判空）；拍：`node tools/plates.cjs /src/main.js b07_end b07`（第三个参数=只加载哪几场，快很多，也不会把字幕和角标拍进去）。拍过以后那一刻的画面又改了（比如安装卡上的字），就要重拍，不然切场那几帧会跳回旧的。现在 b07_end / b09_end / b11_end 是占位图，等前一场做完会重拍。
**实拍序列**：`ctx.clip('starA',864,{at:t=>帧号,x,y,w,h,parent})`。
**音效**：`ctx.sfx('whoosh',t,{gain:-3,pan:.3,rate:1.1,align:'peak',from:.3(从素材第几秒开始取),dur:1,loop:true,fi:.1,fo:.2,wet:.3,lp:900})`。呼啸、上冲类用 `align:'peak'` 对准落点。每个看得见的动作都要有声，但别糊成一片：同一瞬间最多 3 个。
　通用：clap swish(_2 _3) whoosh(_2 _3) whooshbig(_2) slam(_2 _3) crack(_2) shatter(_2) page(_2 _3) page_big(_2) rip(_2) crumple(_2) pen(_2) splash(_2) bubbles(_2) meow(_2 _3) purr rewind(_2) tapestop(_2) scratch(_2) glitch(_2 _3) error gate(_2) unlock(_2) shimmer(_2) ding(_2) notify(_2) suitcase(_2) run servo(_2) slap(_2) tailslap blip(_2 _3) beepdot river underwater night crowd machine riser(_2) revcym subdrop(_2) sub key(随机单键) enter thud stamp snap(_2 _3 _4) bonk kick boom msgin msgout msgbad ok eye tick tock tk rise1 rise2 rise3 collapse hum ring heart flat
　主题与金色：tpl(叮叮叮叮咚，模板每弹一块用；顶点在 .32 秒，用 align:'peak') tpl4(只有四个叮) dong dong_dry timpani(_2) note_1…10 star_1…5 pluck_1…6 tpl_box tpl_8bit tpl_guitar4 tpl_piano4 organ organ_cut arp lift(电梯音乐) bgm_8bit unlight(金光熄灭) lightup foil(_2)(金箔剥落) slot(_2)(老虎机)
　她和道具：crayon(_2) crayonlong(_2)(crayon() 会自己加) bowl ricefall(_2) duck(_2)(戳一下) bat twang band(_2)(橡皮筋拉伸) squish puff leadsnap(笔芯断) drape(_2)(幕布) rings(_2) wheels chain stringpull stringcut printer waterdrop(_2) confetti pixel(像素塌) wave(_2) wind tank roomcold shutter typebell tw_1…8(打字机单键)

## 她 `new Puppet(ctx,{pose,face,x,y,h,seed,parent,z,talk,hi,crop,only})`
- (x,y)=脚底中心，h=整张图边长（人占约 87%）。会自己呼吸、眨眼、摆尾、**对口型**（全片 speaker==='her' 的台词）。不想动嘴 `talk:false`；只念某几句 `only:['b04a']`。
- 姿势（看图 `out/_t/poses.jpg`）：idle refuse(伸左手掌挡) back(背对坐) walk(提灯) write(坐地伏案) fold(坐着折方块) leap(**只给三次飞扑**) swimdown swim dance crossed(抱臂) point(指左) sign(举牌，牌面在图内 x .30–.56 y .50–.685) reach(右手伸高) sleep tailswing(背身甩尾，尾在右) mochi(抱抱枕) tv crouch(蹲) hold(抱着大橘猫)。**新加四个（看图 `out/_t/rig_new.jpg`）**：shout(正面，两脚分开，双拳往两边捶，猫耳往后压) diary(双臂抱着浅青色带锁的日记本，书已经画在图里) scrawl(画面左边那只手举着蓝蜡笔，笔尖朝左上，图内约 [.215,.37]) tug(四分之三朝左，双手叠握像拽绳子，手在图内约 [.33,.61]，尾巴在右)。四个都有 hi 图。`p.pose(t,'refuse',{pop:1.2,face:'no'})` 带挤压；`pop:0` 硬切。
- 表情：neutral soft smile happy cat smug no annoyed angry sulk surprise shock sad cry empty polite sleepy sleep focus shy sparkle deadpan awkward。`p.face(t,'smug',{lid:.5},过渡秒)`。**empty/polite 没有眼睛高光=她不在里面**，只有 b03 被线吊着、b06 被代写后、b12 影子里能用。
- 可动画 `p.p`：x y rot sx sy op lean head headX headY tail(度，正=往下，常用 ±20 以内) ear scale yaw(-1..1 脸朝向) pitch lookX/lookY(眼珠 -1..1；外侧那只眼会自动卡在脸里) **tailOp(0=藏起她自己的尾巴，画了大尾巴的镜头用)** tailAmp hairAmp ahoAmp life(0=所有自发晃动停住)。左右翻面用 `tl.set(p.p,{sx:-1},t)`。
- `p.fx`：tr/tg/tb 染色，fr/fg/fb/fa 填色，rr/rg/rb/ra + rx/ry 边缘光，or/og/ob/oa/ow 描边，sat 饱和度，rimFree(1=边光不设 7 像素上限，故意做错位重影时才用)，diss 溶解，drain 0→1 从头顶往下褪灰。常用光 `light(p,'sea|gold|cold|night|lamp|off'[,ctx,t,d])`。
- `p.swing(t,力)` 甩头发尾巴（特写里 ≤1）；`p.squash(t,力)`；`p.nod(t)`；`p.blink(t)`；`p.stare(t0,t1)` 不眨眼。
- **特写**：`hi:true` 用 4K 图（现有 idle crouch crossed 的高清图，别的姿势先跑 `../venv/bin/python tools/rig.py --hi <姿势>`）。取景用 `...closeUp('crossed','eyes'|'mouth'|'face'|[qx,qy], 屏幕X, 屏幕Y, 两眼间距px, [能看见的矩形])`，连 crop 一起算好。b01/b07/b10 的脸部构图用 `faceShot(ctx,{…})`。
- `spot(p,qx,qy)`：图内坐标现在在屏幕哪里，特效贴着手、尾巴尖时用。
- 猫「麻薯」：pose `catsit` `catwalk`(朝右) `catflop`(躺平)，`talk:false`。

## 公用部件 kit.js（长相统一，别自己另画一套）
- `bubble(ctx,'me'|'other',html,{x,y|right,font,name,tone:'light'|'dark',parent,z})` → `.in(t) .out(t) .chars() .el .b .w .h`
- `repoCard(ctx,'dsh'|'home'|'memo'|'body',{t,out,gold:'性格设定',word:'没有',x:232,y:715,big:1,dark})`：金字被划掉 + 蜡笔字 + 仓库牌 + 她是谁。金字/蜡笔已在画面里另做时传 null。
- `leapOn(ctx,p,{t0,t1,x,y})` 飞扑；`pushRight(ctx,cam,{x,y,z,beats:[a,b]}|{slow:[t,d]})` 往右缘推近。
- `gold(ctx,'字',{x,y,size,align,vertical,ls,parent,z,glow,font,weight})` → `.in(t,{style:'burst|slam|rise|sweep',stagger,sfx}) .sheen(t,d) .out(t) .peel(t,d) .chars[] .w .h`（数字传 `font:'Cinzel'`）；`goldPanel(ctx,{x,y,w,h})`→`.el .in .out`；`goldLine`；`goldStars`。
- `crayon(ctx,'不要。',t,{x,y,size,color,speed,times,align,parent,z})` → `.el .w .h .tEnd .at[] .chars[] .p{op,erase}`；`crayonLine(ctx,[[x,y]…],t,{d,w,color})`；`loop(cx,cy,rx,ry)` 手画圈的点；`scribble(x,y,w,h)` 涂掉。
- `typeBar(ctx,{cx,y,w,skin,hint})` 主人的输入框：`.in .out .type(t,'字',{cps})→结束时刻 .erase(t,{cps,left}) .send(t)`。
- `drawRing(g,{v,gold,R,pop,num,hole})` 圆环；`tickRing(g,{cx,cy,r,lit,gold,alpha,w,rot})` 秒表刻度圈。
- 纸带：`stripTex(cells,{style:'film'|'chat',up})` 做贴图，`drawStrip(g,tex,s=>({x,y,w,sh,tw,op}),{s0,s1,seg})` 沿任意路径画（tw 扭转、急弯不裂）；`filmFrames()` = 本片前面真实画面的格子。
- `slant(ctx,{x,w,skew,bg})` 斜切分屏面板 `.el .in(t,{from}) .out(t,{to})`；`slash(g,{cx,cy,r,a0,a1,u,w,alpha})` 甩尾残影（两头尖的细月牙，w 默认 50；u 到 1 时头不许超过尾巴尖，1→1.4 收掉）；`drawTail(g,{x,y,a,len,bend,w,fl,rim,rw})` 单独一条大尾巴（带和她一样的边缘光）；`drawLock` 一缕头发；`pokeHand(ctx,{size,parent})` 主人的小手；`footShadow(ctx,x,y,w)` 脚下影子。
- `sets.js`：`chatRoom(ctx,{parent})` 暖白聊天框背景；`catBubble(ctx,{parent,right,y,font})` 第 0 秒那条气泡；`seaStage(ctx,cam)` 海底大景。
- `isoCube(g,x,y,边长,{label,glow})` 蓝方块；`Fold`（props.js）三维纸带折方块。

- HUD 小字、跳过键的话、角标、字幕都在 `src/scenes/hud.js|marks.js|subs.js`，由导演统一改；要动就写在交付说明里。底边小字现在是 29 号带垫条，占 y 1031–1074；字幕占 y 960–1024。

## 特效 fx.js
`split(元素)` 拆字；`pop(ctx,字们,t,{from,stagger,dur})`；`slam(ctx,元素,t)`；`type(ctx,元素,t,{cps,times,sfx:'key'})`。
`const L=layer(ctx,{z,parent,blend,res})`：`L.burst(t,x,y,{n,ang,spread,spd,colors,shape,size,grav,life,spark,w,h})` 形状 circle square rect tri shard star rice bubble drop ring heart soft；`L.ring(t,x,y,{r0,r1,width,squash,alpha})`；`L.impact` 打击星；`L.lines(t0,t1,x,y)` 集中线；`L.poof` 烟团；`L.ambient({n,dir,size,shape,colors})` 持续漂浮；`L.add((g,t)=>…)` 自己画（没东西就 `return 0`）。
`shatter(ctx,{src,t,mode:'out|fall|suck',cx,cy,force,grav})` 碎玻璃；`dust` 化沙；`shader(ctx,frag,{parent,z,res,blend,uni:t=>({…})})` WebGL 片元层（自带 vn fbm caus h21）；`DEEP` 深海。

## 省渲染（最后要渲一万多帧）
看不见的东西 `tl.set(层,{autoAlpha:0},t)` 藏掉（藏了的人物、画布、粒子自动不画）；特写给 crop；大面积 `filter: blur`、`mix-blend-mode`、超大 `box-shadow` 尽量少叠；全屏 shader 用 `res:.25~.5`。单帧超过 1 秒就要想办法。

## 看效果（多人同时在用机器，工具会自动排队，别并发开很多）
- `node tools/sheet.cjs --m /src/main.js --s b03 --all --at 0.1,0.4,1.2 --cols 4 --w 640 --out out/_t/b03.jpg` → 用 Read 看。`--s` 后时间是镜头内秒；`--all` 带上字幕、HUD、角标；`--n 24 --t0 0 --t1 5` 均匀取；`--mb 1` 带运动模糊。
- 看动作：对一个动作取连续帧，如 `--at 6.70,6.72,6.74,…`，看预备、过冲、残影。
- 看清晰度：`--at 3.3 --cols 1 --w 1920`。
- 一次别超过 24 帧；每条命令一分钟左右能出。

## 踩过的坑（b01/b02 里都犯过）
- 弹出的面板、气泡**挡住她的脸**：推镜时先想清楚她会落在屏幕哪边。
- 道具用完忘了收，过几秒在别的画面里又冒出来：每个道具都要有「藏」的时刻。
- 她身上已经有一条尾巴，再画一条就穿帮：甩尾用 `p.p.tail` + `slash` 残影。
- 从她身子中间炸出来的粒子会盖住脸：炸开放在她身后的层。
- 甩镜甩出布景边缘：布景要做宽或镜像接一份。
- 太粗的白圈、白色半透明叠加显廉价；冲击波压扁（squash .2）贴地、细一点。
- 主字没对上：字幕已经在说的话，画面里别再打一遍同样的字。
