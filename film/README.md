# 组织介绍视频的源工程

还在做，这里先是阶段备份。画面用代码逐帧画（HTML + GSAP + Canvas + WebGL），再合成视频。

## 授权

- 大肥鱼的形象出自 [@ZipZipPipe](https://space.bilibili.com/4168597)，CC BY-NC-SA 4.0。`assets/poses/` 里的立绘是在它的基础上改编、拆件、绑骨的。
- 所以 `assets/`、`audio/` 和最后的成片也按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 走：署名、不商用、相同方式共享。仓库根上的 MIT 不管这个目录。
- 配音、音效、配乐用 ElevenLabs 生成，背景和小猫用 Gemini 生图。

## 目录

| 目录 | 里面是什么 |
| --- | --- |
| `src/core/` | 时间轴、人物木偶、特效、道具 |
| `src/scenes/` | 每个镜头一个文件 |
| `vo/` | 台词和选用的那一条录音 |
| `booth/` | 录音棚：按台词生成配音、挑条、测时长 |
| `tools/` | 预览、审片图、混音、渲染 |
| `API.md` | 写镜头用的速查 |
