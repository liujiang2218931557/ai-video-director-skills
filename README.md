# AI Video Director Kit
### AI 视频导演 Skill · 短剧与漫剧分镜、镜头衔接、剪辑复盘

给 Codex 等 AI 助手用的四个 Agent Skills。从剧本拆分镜，为可灵 Kling、即梦 Seedance 和 HappyWan 设计视频提示词，回片后检查动作有没有接上、观众有没有看清。附 Python 和 FFmpeg 离线工具。

**AI video director skills for Codex** · Storyboard short dramas and motion comics, plan camera blocking, check shot continuity and review cuts frame by frame. [English quick start](docs/english.md)

**六酱 × ChatGPT** · 人机共创 / Co-created by Liujiang and ChatGPT

<p align="center">
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-pinned.png" width="733" alt="六酱的三条抖音置顶作品，从左到右播放量为 312.9 万、756.9 万、838.8 万"></a><br>
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-profile.png" width="390" alt="六酱的抖音主页，粉丝 8.1 万，获赞 198.4 万"></a>
</p>

<p align="center"><strong>Douyin · 3.129M / 7.569M / 8.388M plays</strong> · 81K followers · 1.984M likes<br>
<sub>抖音主页原图裁切 · 2026-12-31 收到 · 播放量按左至右排列</sub></p>

**六酱的作品** · [抖音号 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [B 站「天不生我六酱」](https://space.bilibili.com/414616291) · [数据来源](docs/reach.md)

### 2026-12-29 · 双平台汇总 · Creator reach

| 作者双平台粉丝 · Followers | 作品播放 · Plays | 《里昂收租记》前四集 · Douyin |
|:---|:---|:---|
| **约 9.35 万** · ~93.5K | **55,858,028** · 55.86M | **5,017,804** · 5.02M |

<sub>抖音 55 条导出作品含 8 条自见，加 B 站历史累计。粉丝未去重，置顶截图及四集数据不另加。[统计口径与逐集数据](docs/reach.md)</sub>

[下载工具包 · Download](https://github.com/liujiang2218931557/ai-video-director-kit/releases/latest)　·　[一分钟试用](#quickstart)　·　[English](docs/english.md)　·　[反馈与复现](https://github.com/liujiang2218931557/ai-video-director-kit/issues/new/choose)

## 《里昂收租记》里遇到的两个剪辑问题

- [第三集 · 甩镜里多出一个人](skills/leon-rent/references/edit.md)。开头画里的人跟着喊，六酱觉得好笑就留下。后面甩镜时同一个人出现两次，才剪掉第 252–257 帧。能把观众逗笑的意外和让人认错位置的穿帮，处理方法不同。
- [第四集 · 12 个切点都对，提包的人怎么还在滑？](skills/leon-rent/references/happywan-walk.md) 码头试拍的切点与参考最多差一帧。盯着鞋底和地上一条缝看，脚踩实之后那条缝还在走。这个段落最后撤了，排查方法留给下一条片子。

## 从你正在做的事开始

| 我想做什么 | 从哪里开始 |
|---|---|
| 写可灵 Kling 的动作戏，想保留角色动势 | [快慢、衔接与省略剪辑](skills/ai-video-director-codex/references/3_分镜/镜头手法.md#快慢动势与省略剪辑) |
| 用即梦 Seedance 写多人分镜，怕站位越切越乱 | [空间底稿和分镜提示词](skills/ai-video-director-codex/references/3_分镜/Seedance.md) |
| 拿一段自己的故事试分镜 | [按任务选一个入口](skills/video-by-task/SKILL.md) |
| 检查前后两镜有没有把同一个动作演两遍 | [运行本地检查](#quickstart) |
| 看片时感觉切太快，想找出哪一拍没看清 | [遮住结果，检查切点](docs/cut.md) |
| 改一版已经剪好的片子，保住选定的表演和原声 | [接着上一版改](skills/ai-video-director-codex/references/4_剪辑/接着上一版改.md) |

<a id="quickstart"></a>

## 一分钟试用 · Quick start

解压后在含有 `skills` 的目录运行。文字检查只需 Python 3.10+，无需 API 密钥或模型额度。

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

[样本](examples/continuity.txt)里女孩先「跑到桥头」，切过去又「已经站在桥头」。终端会标出 **[省略] 镜头1→2**。如果戏在于她要拦谁，上一镜可以只拍她听见汽笛就冲出去。要是她好不容易才跑到，留住抵达，把下一镜交给她的反应。程序标出值得看的两行，剪不剪由你决定。

## 让助手试一次

在助手里打开解压目录，先让它读 [video-by-task](skills/video-by-task/SKILL.md)。可以直接问它下面这个问题。

> 用 video-by-task 看 examples/continuity.txt。一次让观众担心她赶不上，一次让观众好奇她在拦谁。两版分别说清楚你省了哪段、把时间留给了谁。只讨论文本，不生成视频。

### 安装到 Codex 项目

可选用 [Vercel Skills CLI](https://github.com/vercel-labs/skills) 和 Node.js 22.20+。在新的项目目录中执行第一行查看四个模块。第二行会把模块复制到当前项目，遇到同名技能请先备份。只想本地跑上面的 Python 示例可以跳过安装。

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit -a codex -p --skill "*" --copy
~~~

安装后从 `$video-by-task` 开始，具体技术问题可点名 `$ai-video-director-codex`。CLI 需要联网获取工具和仓库。试用不必提交生成任务。

### 手动安装

从以下目录中选择需要的模块，保留目录名和相邻关系，复制到宿主支持的技能目录。用前备份旧版。也可让能读本地文件的助手从对应 SKILL.md 开始。示例命令中以 ai-video-director-codex/ 开头的路径从 skills/ 目录运行，以 scripts/ 或 hooks/ 开头的路径从导演模块目录运行。

| 模块 | 使用场景 |
|---|---|
| [video-by-task](skills/video-by-task/SKILL.md) | 推荐入口，与导演模块一起装，减少重复读文档 |
| [ai-video-director-codex](skills/ai-video-director-codex/SKILL.md) | 从剧本到交付，含检查脚本、白模、剪辑和复盘 |
| [ai-video-story-cases](skills/ai-video-story-cases/SKILL.md) | 可选的编剧对照案例，讲为什么改、换个场景是否还成立 |
| [leon-rent](skills/leon-rent/SKILL.md) | 可选的单项目文字案例，示范如何维护系列创作决定。仅在研究该案例时启用 |

## 视频工具

本包不附带模型、账号、工程、字体、视频、音轨或第三方平台权益。先阅读[脚本说明](skills/ai-video-director-codex/references/脚本用法.md)。媒体处理需要 FFmpeg、ffprobe，确保二者在 PATH 里，或分别设置 FFMPEG 和 FFPROBE。图像分析另用 python -m pip install -r requirements.txt 安装可选依赖。

~~~sh
python -B skills/ai-video-director-codex/scripts/first_view.py source.mp4 before.mp4 --start 72 --before 144
~~~

截取第 72 至 143 帧，零起算。目的是在下一拍出现之前核对观众能获得的线索。仅接受恒定帧率片段，默认保留首条音轨，另有 --mute。使用有权处理的素材，输出到新路径。

- Windows 是主要验证环境。临时配音依赖 Windows 本地语音。历史工具 codex_img.py 需要单独安装和登录 Codex CLI，可能上传输入并消耗额度。检查器、测试均不调用它。
- Blender 及渠道命令行工具自行安装。示例中的文件名、模型表现和时长来自特定创作环境，按当前界面复核。文中创作者指当前导演，案例里的历史选择只作对照。
- 发布脚本只生成本地文件。字幕字体目录可设 DIRECTOR_FONTS。旋转水印依赖自备可信的 wm_orbit.py，目录用 DIRECTOR_WM_DIR 指定，标志图用 DIRECTOR_LOGO 指定。默认示例关闭水印。不要运行来源不明的插件或直接对唯一原件试剪。
- 自动检查默认未安装。hooks 下 JSON 为配置示例，替换占位符、审阅命令后按宿主说明配置。只允许监测专用的副本目录。
- 反馈请附模块、输入格式、最小脱敏复现、期望和实际结果。别上传密钥、客户文件或未授权素材。

## 验证与参与

~~~sh
python -X utf8 -B -m unittest discover -s tests -v
~~~

安装 FFmpeg、ffprobe 后可验证首看截断测试。没有它们时该测试会跳过。欢迎提交最小复现，尤其是程序误报但你认为该保留的剪法。

## 这套工具是怎么一起做出来的

**六酱**发起并维护这个项目，主导导演方法的设计，在实际拍摄和剪辑中验证每次改动，决定哪些经验值得写进 Skill。

**ChatGPT** 参与分镜共创和改片复盘，协助把经验整理成可复用的判断方法。**Codex** 协助开发脚本、测试和打包发布。

比如[对峙那一刀](docs/cut.md)，六酱看完第一版就指出，观众还没看出两人开始对峙，反打就切完了。后来我们让一个人先抬手，等观众想看对手怎么接，再切过去。这次留下来的经验是剪片时多问一句「切之前，观众已经在等谁了？」

## 授权

项目维护与署名归属为六酱（Liujiang）。按内容类型适用以下许可。

| 内容 | 适用许可 |
|---|---|
| 程序代码、脚本、测试、配置示例、钩子和文档中的可执行代码块 | [GNU GPL 第 3 版](LICENSE)（仅此版本，`GPL-3.0-only`） |
| 原创文档，包括 README 和各模块 SKILL.md 中的原创文字 | [知识共享 署名-相同方式共享 4.0 国际](LICENSES/CC-BY-SA-4.0.txt)（`CC-BY-SA-4.0`） |

[主页截图](docs/douyin-profile.png)与[作品封面截图](docs/douyin-pinned.png)仅用于展示创作者作品，均不在上述两项许可范围内，相关权利归各自权利人。

以上许可仅覆盖作者有权授权的内容。许可协议文本沿用各自条款。案例提及的第三方作品、角色、名称、标志、引用片段、软件、字体、模型和媒体素材均保留各自权利。仓库未提供项目视频、服务凭据或第三方模型访问权限。
