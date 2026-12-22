# 《看我干嘛》源工程

mochi-fish 的介绍片，6 分 01 秒（正片 5 分 48 秒，后面跟 13 秒彩蛋），1080p60。画面是代码逐帧画的（HTML + GSAP + Canvas + WebGL），再过一遍后期、混音，压成视频。时间轴是确定的，同一份源码在同一台机器上重渲，画面不会变；换一种 CPU，水下光柱那几处会有很小的差别。

## 授权

- 大肥鱼的形象出自 [@ZipZipPipe](https://space.bilibili.com/4168597)，CC BY-NC-SA 4.0。`assets/poses/` 里的立绘在它的基础上改编、拆件、绑骨。
- 所以 `assets/`、`audio/` 和成片也按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 走：署名、不商用、相同方式共享。仓库根上的 MIT 不管这个目录。
- 配音由 AI 合成，分两步：先用自己部署的 [Fish Audio Drama 3](https://huggingface.co/fishaudio/drama-3) 录（Built with Fish Audio），再用 [yu1大肥鱼](https://modelscope.cn/models/seed200/MYSIR_DFY_YU1) 换音色。音色模型的作者是 [@铭言sir](https://space.bilibili.com/386992101)，CC BY-NC-SA 4.0，模型没有改动，也不放在这个仓库里。
- 编剧、动画、剪辑、实测：Claude。片尾橙头发那位（`assets/poses/cl_*`）是照一张 Claude 拟人图改绘的。
- 配乐、部分音效由 ElevenLabs 生成；其余音效是代码合成的，主题那几个音和八音盒用 FluidR3 音色库弹出来。她的各种姿势由 Gemini 照着原形象改绘，再拆件绑骨；背景和小猫也是 Gemini 画的。
- 手写字的笔画来自 hanzi-writer-data（Make Me a Hanzi，Arphic Public License）。字体都是 SIL OFL：昭源环方、思源黑体、思源宋体、站酷快乐体、霞鹜漫黑、JetBrains Mono、Google Sans、Cinzel。
- 片里提到的 vrc-body，派生自 HoppouAI/ProjectGabriel-Remastered，动作模型 Kimodo / ARDY 来自 NVIDIA；trillion-context 派生自 [billion-context](https://github.com/ranxianglei/billion-context)。

## 目录

| 目录 | 里面是什么 |
| --- | --- |
| `script/` | 分镜：`FINAL.md` 是第一版，`V2.md` 是第二版改了什么，两份打架的时候听 `V2.md` 的 |
| `src/core/` | 时间轴、节拍表、人物木偶、特效、界面层、公用部件 |
| `src/scenes/` | 每场一个文件：`b01` 到 `b12` 是正片，`pa1`、`pa2`、`pa3` 是三张实测纸，`set` 是「不用全装」，`egg` 是片尾字幕后面的彩蛋；`subs` 字幕、`hud` 界面、`marks` 小字贯穿全片 |
| `vo/` | 台词、每句开口的时刻、选用了哪一遍录音 |
| `voicekit/` | 配音用的录音清单和脚本：每句写了几种演法，交给 Drama 3 去录。录好以后由 `tools/revoice.py` 换音色，参数在 `vo/voice.json` 的 `revoice` 里 |
| `evidence/` | 片里三张实测纸的测法、题目、原始结果和核对脚本，没赢的也在里面 |
| `booth/` | 录音棚：配音、音效、主题动机、配乐 |
| `art/` | 生图用的提示词和客户端 |
| `starfilm/` | 用示例数据录 dsh-fish 真的记忆星图页面 |
| `tools/` | 预览、审片图、混音、渲染、质检 |
| `API.md` | 写镜头用的速查 |
| `UPLOAD.md` | 投稿用的标题、简介、置顶评论 |

## 怎么渲

要 Node 22、Python 3.11 以上、ffmpeg 和 Playwright 的 Chromium。没有显卡也能渲，只是慢：4 核机器渲一遍 1080p60 要两个多小时。

`tools/` 里的脚本按「`film/` 的上一级有个 Python 虚拟环境 `venv/`」来找解释器，里面要装 `numpy opencv-python-headless pillow soundfile scipy librosa pedalboard pyloudnorm pypinyin fonttools brotli`。

下面这几样太大或者不该放进来，没进仓库，第一次要自己补：

- `fonts/`：把上面列的字体按 `src/base.css` 里的文件名放好，跑 `python tools/subset.py` 裁小。
- `assets/clips/`：录像序列，几百 MB。星图用 `starfilm/` 里的脚本录；b06 那段用 `node tools/clip.cjs b06 5.9 17.7 30 b06` 拍。
- `audio/` 里存的是 ogg；`data/music.json`、`audio/sfx.json` 指着哪个文件，就用哪个。配音的单句录音不放进仓库，字幕和口型的时刻在 `data/vo.json` 里，没有录音也能渲画面。
- 换音色那步（`tools/revoice.py`）要 `film/` 的上一级有个 `vc/`：放 `voicekit/rvc.py`、RVC 的推理源码（PyPI 上的 rvc_python）、底模（contentvec、rmvpe）和音色模型。只渲画面用不到它。

```bash
npm install
```

```bash
node tools/beats.cjs && node tools/cues.cjs && ../venv/bin/python tools/mix.py out/mix.wav
```

声音混好以后，一条命令出片。b06 的小画面、全片画面、压片、体检和审片小样都在里面，中途断了再跑一遍，渲好的段不会重来：

```bash
WORKERS=4 bash tools/final.sh out/mix.wav
```

改了某一场，只重渲那一场（场号后面可以带场内的秒数范围）：

```bash
REDO=b03,b10@2-6 bash tools/final.sh out/mix.wav
```

看单帧用 `tools/sheet.cjs`，从成片里抽帧用 `tools/strip.py`，查有没有字掉到系统字体上用 `tools/fontcheck.cjs`。
