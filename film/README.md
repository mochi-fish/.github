# 组织介绍视频的源工程

还在做，这里先是阶段备份。画面用代码逐帧画（HTML + GSAP + Canvas + WebGL），再合成视频。

## 授权

- 大肥鱼的形象出自 [@ZipZipPipe](https://space.bilibili.com/4168597)，CC BY-NC-SA 4.0。`assets/poses/` 里的立绘是在它的基础上改编、拆件、绑骨的。
- 所以 `assets/`、`audio/` 和最后的成片也按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 走：署名、不商用、相同方式共享。仓库根上的 MIT 不管这个目录。
- 配音、配乐、大部分音效用 ElevenLabs 生成；她的各种姿势用 Gemini 照着原形象改绘，再拆件绑骨；背景和小猫也是 Gemini 生图。

## 目录

| 目录 | 里面是什么 |
| --- | --- |
| `script/` | 定稿分镜：每一拍画面、台词、字、声音 |
| `src/core/` | 时间轴、节拍表、人物木偶、特效、HUD、公用部件 |
| `src/scenes/` | 每个镜头一个文件 |
| `vo/` | 台词和选用的那一条录音 |
| `booth/` | 录音棚：配音、音效、主题动机、配乐 |
| `starfilm/` | 用示例数据录 dsh-fish 真的记忆星图页面 |
| `tools/` | 预览、审片图、混音、渲染 |
| `API.md` | 写镜头用的速查 |

录像序列（几百 MB）和渲染产物不进仓库，用上面的脚本能重新拍出来。
