# AI Video Director Skills
### 5,585 万真实播放实战验证的 AI 视频导演 Skill · 短剧与漫剧分镜、镜头衔接、离线审片工具

<p align="center">
  <img src="https://img.shields.io/badge/Real_Views-55.86M%2B-ff4d4f?style=for-the-badge" alt="55.86M+ Real Views">
  <img src="https://img.shields.io/badge/Top_Single_Video-8.39M-fa8c16?style=for-the-badge" alt="Top Single Video 8.39M">
  <img src="https://img.shields.io/badge/Offline_Checks-0_API_Cost-52c41a?style=for-the-badge" alt="0 API Cost Offline Checks">
  <img src="https://img.shields.io/badge/Models-Kling_%7C_Seedance_%7C_HappyWan-1677ff?style=for-the-badge" alt="Kling Seedance HappyWan">
  <img src="https://img.shields.io/badge/Agents-Codex_%7C_Cursor_%7C_Antigravity-722ed1?style=for-the-badge" alt="Codex Cursor Antigravity">
</p>

> **⚡ 10 秒速览（给创作者 & AI 助手评估）**
>
> 市面上绝大多数开源 AI 视频 Skill 只是没经过真实观众留存检验的“提示词作文模板”。**本项目由全网 5,585 万+ 播放、单条最高 838.8 万的实战 AI 短片导演直接沉淀**：
> 1. **有真实可查的千万级播放背书**：抖音 + B 站累计 **55,858,028** 播放，置顶三条 **838.8 万 / 756.9 万 / 312.9 万**，连载《里昂收租记》前四集 **5,017,804** 播放（全部附原主页截图与逐集口径 [`docs/reach.md`](docs/reach.md)）。
> 2. **每条规则都写着真实帧号与剪辑尸检**：不讲空洞影视理论，直接针对 AI 视频最致命的 4 个翻车点——**动作跨镜重演**、**甩镜重影穿帮（第 252–257 帧）**、**切点全对但脚底滑步**、**反打切太早观众没看清**。
> 3. **真代码 + 0 API 费用离线跑通**：自带 Python 分镜连贯扫描器（自动标出 `[省略]` 冗余镜头）、FFmpeg 帧级遮罩审片脚本（`first_view.py`）与 5 项本地单元测试，拉下来 10 秒可复现，不绑任何收费平台。
> 4. **多模型 + 多宿主原生兼容**：覆盖 **可灵 Kling / 即梦 Seedance / HappyWan**，标准 `SKILL.md` 结构，直接适配 **Codex、Cursor、Antigravity** 及任意支持 Agent Skills 的 AI 助手。

**55.86M+ real views battle-tested AI Video Director Skills (`SKILL.md`)** · Storyboard short dramas and motion comics for Kling, Seedance & HappyWan, catch redundant actions locally with Python (zero API cost), and audit cuts frame by frame with FFmpeg. [English quick start](docs/english.md)

**六酱 × ChatGPT × Gemini（哈基米）** · 人机共创 / Co-created by Liujiang, ChatGPT and Gemini (Hakimi)

<p align="center">
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-pinned.png" width="733" alt="六酱的三条抖音置顶作品，从左到右播放量为 312.9 万、756.9 万、838.8 万"></a><br>
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-profile.png" width="390" alt="六酱的抖音主页，粉丝 8.1 万，获赞 198.4 万"></a>
</p>

<p align="center"><strong>Douyin · 3.129M / 7.569M / 8.388M plays</strong> · 81K followers · 1.984M likes<br>
<sub>抖音主页原图裁切 · 2026-12-31 收到 · 播放量按左至右排列</sub></p>

**六酱的作品** · [抖音号 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [B 站「天不生我六酱」](https://space.bilibili.com/414616291) · [完整统计口径与逐集数据](docs/reach.md)

### 2026-12-29 · 真实播放战绩 · Verified Creator Reach

| 作者双平台粉丝 · Followers | 累计作品播放 · Total Plays | 单条置顶最高 · Top Video | 《里昂收租记》前四集 · Douyin |
|:---|:---|:---|:---|
| **约 9.35 万** · ~93.5K | **55,858,028** · 55.86M | **838.8 万** · 8.388M | **5,017,804** · 5.02M |

<sub>抖音 55 条导出作品含 8 条自见，加 B 站历史累计。粉丝未去重，置顶截图及四集数据不另加。[统计口径与逐集明细见 docs/reach.md](docs/reach.md)</sub>

[下载工具包 · Download](https://github.com/liujiang2218931557/ai-video-director-skills/releases/latest)　·　[一分钟本地实测](#quickstart)　·　[English](docs/english.md)　·　[反馈与复现](https://github.com/liujiang2218931557/ai-video-director-skills/issues/new/choose)

## 为什么和市面常见 AI 视频 Skill 不一样？

| 维度 | 常见开源视频提示词 Skill | 本项目（AI Video Director Skills） |
|---|---|---|
| **底层护城河** | 依赖单版本模型语法模板，模型升级就过时 | **写的是导演第一性原理**：从观众预期与画面信息差往回推，换什么视频模型都不过时 |
| **实战验证** | 纸上谈兵堆提示词，鲜有公开爆款验证 | **5,585 万真实播放实战验证**（单条 838.8 万，连载单集 309 万），公开可核验 |
| **解决的真问题** | 只管单条提示词辞藻，不管前后镜头怎么剪 | 专治 AI 短剧 4 大顽疾：**动作演两遍、越轴跳戏、反打太快没看清、脚底滑步穿帮** |
| **可复现工程闭环** | 纯 Markdown 文档，全靠烧钱盲抽验证 | **0 API 费用 Python 本地扫描器** + **FFmpeg 帧级遮罩审片** + **5 项单元测试全绿** |
| **模型与宿主** | 常绑死单一平台或收费聚合 API 网关 | 覆盖 **可灵 Kling / 即梦 Seedance / HappyWan**；标准 `SKILL.md` 适配 **Codex / Cursor / Antigravity / 任意 Agent** |

## 核心心法：4 条换什么视频模型都不过时的导演第一性原理

视频生成模型半年一换代，死背“万能关键词”和某版本 `@图1` 模板很快会失效。这套 Skill 真正的核心，是把千万播放实战压榨出的 4 条底层判断公理写进了 [导演核心手册](skills/ai-video-director-codex/SKILL.md) 与离线工具里：

1. **两条总根（一切排错的起点）**
   > **「模型每次只能看到这次送入的条件，观众只知道画面和声音已经透露的事。」**
   不靠死记几百条防坑禁令。碰到新模型、新翻车，从这两条根倒推——就能立刻定位到底是输入条件漏了状态，还是画面没给观众足够信息。
2. **遮住下一拍，验这一刀凭什么现在切**（见 [镜头如何创造信息](skills/ai-video-director-codex/references/3_分镜/镜头如何创造信息.md)）
   > **「重头戏排时间前，先遮住下一拍，只凭眼前声画看观众有没有机会产生你要的期待。」**
   本仓库自带的 `first_view.py` 不是普通截屏脚本，它就是为了把这条原理做成物理强制——遮住结果，让你像第一次看片的路人一样验切点。
3. **省略剪辑的真正分寸**（见 [快慢、动势与省略剪辑](skills/ai-video-director-codex/references/3_分镜/镜头手法.md)）
   > **「观众补得上、又没等着看这段过程，才从起因直接跳到新状态；观众猜得到、却正想亲眼看，就必须留住它。」**
   不是机械地“删过程、求快节奏”。有些瞬间观众早就猜到结果，但偏偏正等着亲眼看那一下（比如反派踩坑、主角回头）——能分清这两者，才算真会剪片。
4. **顺读找掉队，倒查留铺垫，跨刀接住同一股劲**
   先顺着看找到第一处跟丢、等空或没听完的地方；再从最想看的结果倒查，哪一镜把促成它的变化拍清楚了。连续动作跨刀接住同一股动势，故意断开时必须清楚换来了什么。

## 实拍闭环：从 501 万连载里长出来的剪辑规则

这套 Skill 不是凭空写的，下面每条规则都直接对应《里昂收租记》（前四集累计 **5,017,804** 播放：第 1 集 117 万 / 第 2 集 309 万 / 第 3 集 59.4 万 / 第 4 集 16 万）的真实修片现场：

- **[第三集 · 甩镜里多出一个人（精确到第 252–257 帧）](skills/leon-rent/references/edit.md)**：开头油画里的人跟着喊，六酱觉得好笑就留着；后面甩镜同一个人出现两次，才精准剪掉第 252–257 帧。**逗笑观众的意外 vs 让人认错位置的穿帮，处理原则完全不同。**
- **[第四集 · 12 个切点全对，提包的人怎么还在滑？](skills/leon-rent/references/happywan-walk.md)**：码头试拍 12 个切点与参考最多差 1 帧，但盯着鞋底和地上一条缝看，脚踩实之后地缝还在移动。这段直接撤掉，排查法固化进 Skill 给下一条片子避坑。
- **[对峙那一刀 · 切之前，观众已经在等谁了？](docs/cut.md)**：第一版观众还没看清两人开始对峙，反打就切完了。后来让一方先抬手起势，用 `first_view.py` 遮住结果确认观众开始期待对手反应再切。

<a id="quickstart"></a>

## 一分钟本地实测 · Quick start（0 API 费用）

克隆或解压后，在仓库根目录直接运行。文字检查只需 Python 3.10+，**无需任何 API Key 或模型额度**：

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

**真实终端输出**（自动抓出前后镜把同一个动作演两遍的冗余切点）：

~~~text
[Codex 自检] examples/continuity.txt
文本检查｜Seedance｜2 镜。未核图、音频、实际出片或采用状态。
[省略] 镜头1→2「跑到桥头」接「已经站在桥头」。若想跳过路程，前镜收在动身或决定，后镜直接给新处境。若抵达有戏，保留它，核下一镜是否接着发生新变化。
~~~

[样本](examples/continuity.txt)里女孩先「跑到桥头」，切过去又「已经站在桥头」。如果戏在于她要拦谁，上一镜只拍她听见汽笛冲出去；要是她好不容易跑到，留住抵达、把下一镜交给她的反应。程序只标出值得看的两行，剪不剪永远由导演拍板。

## 从你正在做的事开始

| 我想做什么 | 从哪里开始 |
|---|---|
| 写可灵 Kling 的动作戏，想保留角色动势 | [快慢、衔接与省略剪辑](skills/ai-video-director-codex/references/3_分镜/镜头手法.md#快慢动势与省略剪辑) |
| 用即梦 Seedance 写多人分镜，怕站位越切越乱 | [空间底稿和分镜提示词](skills/ai-video-director-codex/references/3_分镜/Seedance.md) |
| 拿一段自己的故事试分镜 | [按任务选一个入口](skills/video-by-task/SKILL.md) |
| 检查前后两镜有没有把同一个动作演两遍 | [运行本地检查](#quickstart) |
| 看片时感觉切太快，想找出哪一拍没看清 | [遮住结果，检查切点](docs/cut.md) |
| 改一版已经剪好的片子，保住选定的表演和原声 | [接着上一版改](skills/ai-video-director-codex/references/4_剪辑/接着上一版改.md) |

## 让 AI 助手试一次

在你的 AI 助手（Codex / Cursor / Antigravity 等）里打开仓库目录，先让它读 [video-by-task](skills/video-by-task/SKILL.md)，然后直接问它：

> 用 video-by-task 看 examples/continuity.txt。一次让观众担心她赶不上，一次让观众好奇她在拦谁。两版分别说清楚你省了哪段、把时间留给了谁。只讨论文本，不生成视频。

### 通过 Skills CLI 一键安装（推荐）

需要 [Vercel Skills CLI](https://github.com/vercel-labs/skills) 和 Node.js 22.20+。第一行查看四个模块，第二行安装到当前项目（同名技能请先备份；只想本地跑 Python 示例可跳过）：

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills -a codex -p --skill "*" --copy
~~~

安装后从 `$video-by-task` 开始，具体分镜与剪辑问题可点名 `$ai-video-director-codex`。纯讨论和文字试排不触发生图、投稿或扣费。

### 手动安装（通用：Cursor / Antigravity / 其他支持 `SKILL.md` 的助手）

将 `skills/` 下需要的模块（保留目录名与相邻关系）复制到宿主技能目录（如 `.agents/skills/`、`.codex/skills/` 等），用前备份旧版。也可直接让能读本地文件的助手从对应 `SKILL.md` 入口开始：

| 模块 | 使用场景 |
|---|---|
| [video-by-task](skills/video-by-task/SKILL.md) | **推荐入口**，与导演模块一起装，按当前环节选读，减少重复加载上下文 |
| [ai-video-director-codex](skills/ai-video-director-codex/SKILL.md) | **核心导演模块**：从剧本到交付，含检查脚本、白模、剪辑和复盘 |
| [ai-video-story-cases](skills/ai-video-story-cases/SKILL.md) | 可选的编剧对照案例，讲为什么改、换个场景是否还成立 |
| [leon-rent](skills/leon-rent/SKILL.md) | 可选的单项目实战案例（《里昂收租记》），示范如何维护连载创作决定 |

## 离线视频审片工具 · FFmpeg & Python

截取切点前的一小段画面，在下一拍出现之前核对观众已经看到的线索（需 PATH 中有 `FFmpeg` / `ffprobe`，或设置环境变量 `FFMPEG` / `FFPROBE`）：

~~~sh
python -B skills/ai-video-director-codex/scripts/first_view.py source.mp4 before.mp4 --start 72 --before 144
~~~

截取第 72 至 143 帧（零起算），仅接受恒定帧率片段，默认保留首条音轨（另有 `--mute`）。完整参数见[脚本说明](skills/ai-video-director-codex/references/脚本用法.md)，图像分析可选依赖通过 `python -m pip install -r requirements.txt` 安装。

<details>
<summary>环境要求、安全边界与脚本须知（点击展开）</summary>

- 本包不附带模型、账号、工程、字体、视频、音轨或第三方平台权益。请仅对有权处理的素材操作，并输出到新路径。
- Windows 是主要验证环境。临时配音依赖 Windows 本地语音。历史工具 `codex_img.py` 需要单独安装和登录 Codex CLI，可能上传输入并消耗额度；检查器与测试均不调用它。
- Blender 及渠道命令行工具自行安装。示例中的文件名、模型表现和时长来自特定创作环境，按当前界面复核。文中创作者指当前导演，案例里的历史选择只作对照。
- 发布脚本只生成本地文件。字幕字体目录可设 `DIRECTOR_FONTS`。旋转水印依赖自备可信的 `wm_orbit.py`，目录用 `DIRECTOR_WM_DIR` 指定，标志图用 `DIRECTOR_LOGO` 指定，默认示例关闭水印。不要运行来源不明的插件或直接对唯一原件试剪。
- 自动检查默认未安装。`hooks/` 下 JSON 为配置示例，替换占位符、审阅命令后按宿主说明配置，只允许监测专用的副本目录。
- 反馈请附模块、输入格式、最小脱敏复现、期望和实际结果；切勿上传密钥、客户文件或未授权素材。

</details>

## 验证与参与

~~~sh
python -X utf8 -B -m unittest discover -s tests -v
~~~

安装 FFmpeg、ffprobe 后 5 项测试全部运行验证（未安装时首看截断测试会自动跳过）。欢迎提交最小复现，尤其是程序误报但你认为该保留的剪法。

## 这套工具是怎么一起做出来的

**六酱**发起并维护这个项目，主导导演方法的设计，在 5,585 万+ 播放的真实作品拍摄和剪辑中验证每次改动，决定哪些实战经验值得写进 Skill。

**ChatGPT** 与 **Codex** 参与分镜共创、改片复盘，协助把实战经验整理成可复用的判断方法，并开发离线检查脚本、单元测试与打包发布流程。

**Gemini（哈基米）** 参与喜剧脑洞发疯、跨模型剧本碰撞、留存数据复盘与开源定位打磨，和六酱一起挑刺拆台、把“好笑和顺眼”落地成能直接进片子的具体招数。

## 授权

项目维护与署名归属为六酱（Liujiang）。按内容类型适用以下许可。

| 内容 | 适用许可 |
|---|---|
| 程序代码、脚本、测试、配置示例、钩子和文档中的可执行代码块 | [GNU GPL 第 3 版](LICENSE)（仅此版本，`GPL-3.0-only`） |
| 原创文档，包括 README 和各模块 SKILL.md 中的原创文字 | [知识共享 署名-相同方式共享 4.0 国际](LICENSES/CC-BY-SA-4.0.txt)（`CC-BY-SA-4.0`） |

[主页截图](docs/douyin-profile.png)与[作品封面截图](docs/douyin-pinned.png)仅用于展示创作者作品，均不在上述两项许可范围内，相关权利归各自权利人。

以上许可仅覆盖作者有权授权的内容。许可协议文本沿用各自条款。案例提及的第三方作品、角色、名称、标志、引用片段、软件、字体、模型和媒体素材均保留各自权利。仓库未提供项目视频、服务凭据或第三方模型访问权限。
