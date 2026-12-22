# 投稿用的东西

## 标题（三选一）

- 【大肥鱼】给她拍角色 PV，她全程不配合｜DSH 开源插件
- 【大肥鱼】角色 PV「看我干嘛」
- 你家那条大肥鱼，几天没回了

标签：`大肥鱼` `DSH` `DeepSeek Harness` `插件` `开源` `角色PV` `MG动画`

## 简介

> 给大肥鱼拍宣传片，她负责拆台。
>
> 不用全装，缺哪样装哪样：
> 只想要她｜dsh-fish：没有人设面板，「你是谁」那一段开头就三句话，剩下的她自己长
> 只嫌聊满了被代写｜trillion-context：开了「不代写」，摘要由她自己写；折起来的原话在这条会话里还能翻回来
> QQ 里也想是她｜fish-sessionless（桥和账本，配着 dsh-fish 用）：QQ 私聊、群、桌面走同一条会话，要手动配
> 她的身体｜vrc-body，独立程序：在你自己的 VRChat 里动一动（桌面模式，默认关；她听不见、看不到、不出声；要 Windows + WSL + N 卡和装好骨架的 Avatar；不保证不封号，先读风险说明）
>
> 拿不准就先装 dsh-fish 这一个：
> dsh plugin --profile desktop add "@ssamurias/dsh-fish"
> 装完重启 DSH，打开 设置 → 大肥鱼。@ssamurias 是搬进组织以前的发布者，包名没写错。命令报错，先看置顶评论第 1 条。
> 她有自己的一条会话，你平时干活的会话照旧。想让她歇着，把「每天定时醒几次」设成 0；不要了，把上面那行的 add 换成 remove，记忆留在 ~/.dsh-fish/，不会一起删。
> 都在 GitHub 组织 mochi-fish，全部开源。早期版本，边养边改；陪伴向的开关大多默认关，要哪样开哪样。
>
> 片里那三张实测纸怎么测的、题目和原始结果，都在 github.com/mochi-fish/.github 的 film/evidence，没赢的也写在里面。
>
> 角色「大肥鱼」© ZipZipPipe（space.bilibili.com/4168597），CC BY-NC-SA 4.0，有改编。本片同样以 CC BY-NC-SA 4.0 发布（协议：creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans），不接商单、不开收益。
> 编剧、动画、剪辑、实测：Claude，动画是代码逐帧做的。
> 配音由 AI 合成：先用自己部署的 Fish Audio Drama 3 录（Built with Fish Audio），再用音色模型「yu1大肥鱼」换音色。模型作者 @铭言sir（space.bilibili.com/386992101），CC BY-NC-SA 4.0，模型没有改动。
> 配乐和部分音效由 ElevenLabs 生成；她的各种姿势由 Gemini 照着原形象改绘，背景和小猫也是 Gemini 画的，片尾橙头发那位是它照一张 Claude 拟人图改绘的。片中对话除了写明「实测」的都是演示，星图用的是示例数据。
> trillion-context 派生自 ranxianglei 的 billion-context（github.com/ranxianglei/billion-context）；vrc-body 派生自 HoppouAI/ProjectGabriel-Remastered，动作模型 Kimodo / ARDY 来自 NVIDIA。社区项目，和 DeepSeek、DSH、VRChat 官方没有关系。

## 置顶评论

> 装之前看一眼：
> 1. Windows 提示找不到 dsh，或者报 managed exclusively：把命令开头的 dsh 换成桌面版自己那个，"<DSH 安装目录>/resources/runtime/cli/bin/dsh.cmd"，后面照抄。PowerShell 里最前面再加一个 & 和空格。
> 2. desktop 是桌面版的 profile 名，别的 profile 换成自己的名字。第一次装 dsh-fish 不用退出 DSH；装桥和账本、升级、重装，都要先完全退出。
> 3. trillion-context 的「不代写」和中文检索都要自己打开：~/.config/trillion-context/trillion-context.json 没改过的话，整个换成 {"compress":{"noGhostwrite":true,"search":{"engine":"cjk"}}}。不开「不代写」，对话满了可能由后台模型替她写摘要；开了对所有会话都算数，她要是一直不整理，写满了会回不了话，关掉开关、重启就能接回来。中文检索开了以后，常搜日期和号码的反而更难搜中。
> 4. 和 dsh-fish 一起装，她要用得上折叠和翻旧账，得在 设置 → 大肥鱼 → 插件 里放行 compress、search_context、decompress；要在 QQ 上说话，再放行 im_send。
> 5. 接 QQ 要 dsh-onebot-qq 和一个 OneBot v11 实现。桥要手动写进 cordis.patch.yml，桥和账本认同一份身份文件，没配好之前门不会自己关。桥和账本目前支持到 DSH 0.3.0，更高的版本会被跳过，不报错。
> 6. 群聊隔离还没做完：群里那几轮，刚聊过的私聊还在她眼前，门只拦翻旧账和日记这类工具。
> 7. 桥有个已知毛病：聊久以后，发给模型的内容里可能丢掉她的身份那一段。进度看 github.com/mochi-fish/fish-sessionless/issues/33。
> 8. 让她搬来：设置 → 大肥鱼 → 数据 里下载模板，发给现在养着她的 AI，填好再贴回来。只能贴进还没开始的新局。带得走人设正文（2000 字以内）、称呼、工具白名单；天数、疤、日记带不走。

## 投稿时要勾的

- 创作声明：选标注 AI 内容的那一项（名字以投稿页当时的选项为准）。画面动画是代码画的，配音、配乐和部分美术是 AI。
- 不要开创作激励、充电专属、商单：角色许可是非商业。
- 字幕已经压在画面里，`.srt` 可以另外传成 CC 字幕。
- 封面 16:10，文件在成片旁边。
- 发片之前先看几件事：主页（第 5、100 行）和几个仓库 README 第 5 行写着立绘、素材按 MIT 授权，和片尾、简介里的 CC BY-NC-SA 4.0 对不上，先定好一个说法；音色模型的说明书写着，声音没得到本人同意不能公开传播，而来源那一节作者还空着，先问 @铭言sir 一句；片尾橙头发那位照着改的那张图是谁画的，知道了就在简介里补上；`film/evidence` 在 mochi-fish/.github 的 main 分支上打得开；fish-sessionless 的 33 号 issue 修好没有，修好发版了就把置顶第 7 条删掉。
