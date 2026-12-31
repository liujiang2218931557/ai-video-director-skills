# AI Video Director Skills
### AI 视频导演 Skill · 短剧与漫剧分镜、镜头衔接、省略剪辑与离线审片工具

<p align="center">
  <img src="https://img.shields.io/badge/Creator_Plays-55.86M-2f54eb?style=flat-square" alt="55.86M Creator Plays">
  <img src="https://img.shields.io/badge/Offline_Checks-Python_%2B_FFmpeg_(0_API)-389e0d?style=flat-square" alt="Offline Checks Python + FFmpeg">
  <img src="https://img.shields.io/badge/Models-Kling_%7C_Seedance_%7C_HappyWan-595959?style=flat-square" alt="Kling Seedance HappyWan">
  <img src="https://img.shields.io/badge/Agents-Codex_%7C_Cursor_%7C_Antigravity-595959?style=flat-square" alt="Codex Cursor Antigravity">
</p>

一套从真实爆款短片生产中沉淀的 AI 视频导演 Agent Skills（标准 `SKILL.md`，包含 4 个模块与 14 个本地 Python / FFmpeg 工具）。面向 **可灵 Kling、即梦 Seedance、HappyWan** 的分镜设计、动势衔接、省略剪辑与帧级审片；适配 **Codex、Cursor、Antigravity** 及任意支持 `SKILL.md` 的 AI 助手。本地文字检查与剪辑校验均无需 API 密钥或模型额度。

**AI video director skills (`SKILL.md`)** backed by **55.86M creator plays (rounded)** · Storyboard short dramas and motion comics for Kling, Seedance & HappyWan, catch redundant actions across cuts locally with Python (zero API cost), and inspect shot timing frame by frame with FFmpeg. [English quick start](docs/english.md)

**六酱 × ChatGPT × Gemini（哈基米）** · 人机共创 / Co-created by Liujiang, ChatGPT and Gemini (Hakimi)

[四组实片 A/B 对照](docs/takes.md) · [可灵实操](skills/ai-video-director-codex/references/3_分镜/Kling.md) · [立即试用](#quickstart)

## 创作者实战数据 · Creator Reach（2026-12-29）

| 指标 | 数据 | 口径说明 |
|:---|:---|:---|
| **双平台累计作品播放** | **55,858,028（5,585.8 万）** | 抖音 55 条导出作品（50,215,405）+ B 站历史累计（5,642,623） |
| **抖音三条置顶作品** | **312.9 万 / 756.9 万 / 838.8 万** | 主页粉丝 8.1 万，获赞 198.4 万（2026-12-31 原图裁切） |
| **《里昂收租记》前四集（抖音）** | **5,017,804（501.8 万）** | 第 1 集 `1,170,543` · 第 2 集 `3,092,872` · 第 3 集 `594,266` · 第 4 集 `160,123` |
| **双平台粉丝合计** | **约 9.35 万** | 抖音约 8.04 万 + B 站 13,107（未跨平台去重） |

<sub>抖音导出含 47 条公开、8 条自见。数据由作者汇总，衡量作品触达。置顶截图和四集播放不重复相加。完整口径与逐集记录见 [docs/reach.md](docs/reach.md)。</sub>

<p align="center">
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-pinned.png" width="733" alt="六酱的三条抖音置顶作品，从左到右播放量为 312.9 万、756.9 万、838.8 万"></a><br>
  <a href="https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO"><img src="docs/douyin-profile.png" width="390" alt="六酱的抖音主页，粉丝 8.1 万，获赞 198.4 万"></a>
</p>

**六酱的作品主页** · [抖音号 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [B 站「天不生我六酱」](https://space.bilibili.com/414616291) · [下载工具包](https://github.com/liujiang2218931557/ai-video-director-skills/releases/latest) · [一分钟本地实测](#quickstart) · [English](docs/english.md) · [反馈与复现](https://github.com/liujiang2218931557/ai-video-director-skills/issues/new/choose)

## 核心心法：4 条不随视频模型换代失效的导演第一性原理

视频模型的语法和参数每隔几个月就会迭代，但决定一条片子好不好看的底层判断不变。这套 Skill 的核心是将实战提炼出的 4 条判断公理写入 [导演核心手册](skills/ai-video-director-codex/SKILL.md)，并配套离线脚本落地校验：

1. **两条总根（排错起点）**
   > **「模型每次只能看到这次送入的条件，观众只知道画面和声音已经透露的事。」**
   不依赖死记数百条静态禁令；遇到新模型或画面偏离时，从输入条件和观众信息差两端倒推原因。
2. **遮住下一拍，验这一刀凭什么现在切**（见 [镜头如何创造信息](skills/ai-video-director-codex/references/3_分镜/镜头如何创造信息.md)）
   > **「重头戏排时间前，先遮住下一拍，只凭眼前声画看观众有没有机会产生你要的期待。」**
   仓库内的 `first_view.py` 用来在物理上强制执行这条原则——截断后果画面，按第一次看片的视角核对切点。
3. **省略剪辑的分寸**（见 [快慢、动势与省略剪辑](skills/ai-video-director-codex/references/3_分镜/镜头手法.md)）
   > **「观众补得上、又没等着看这段过程，才从起因直接跳到新状态；观众猜得到、却正想亲眼看，就必须留住它。」**
   区分为省时间该删的过渡，与观众正期待目睹的兑现瞬间。
4. **顺读找掉队，倒查留铺垫，跨刀接住同一股劲**
   先顺着看找到第一处跟丢、等空或没听完的地方；再从结果倒查哪一镜把变化拍清楚了。连续动作跨切点承接同一股动势，刻意断开时明确交换到的效果。

## 技术路线差异

| 维度 | 传统单镜提示词思路 | 本工具包（导演判断 + 离线校验闭环） |
|---|---|---|
| **关注重心** | 单条提示词的画质、光影与镜头词堆砌 | 跨镜头的信息传递、空间站位、动作连贯与观众期待 |
| **验证方式** | 提交生成后凭体感抽卡试错 | **Python 本地扫描**（提示疑似动作跨镜重演）+ **FFmpeg 帧级遮罩审片** + 单元测试 |
| **经验沉淀** | 通用规则或单版本模型语法表 | 绑定真实项目帧级复盘（含保留意外与撤稿案例），按模型换代仍可复用 |
| **平台耦合** | 常绑定特定 API 网关或单一客户端 | 纯本地文档与开源脚本，适配 Kling / Seedance / HappyWan 及标准 `SKILL.md` 宿主 |

## 抽卡选片 · 为什么留下这一条？

**同一个人挥手，哪一辆车得刹车？** 左边 CJ 还在人行道上，右边已经挡在车前。观众刚看见他迈步，下一眼就坐到了车里。

[![第六集左边在路边挥手，右边从车内看到拦路的 CJ，点击查看四组实片对照](docs/takes/c01.jpg)](docs/takes.md#c01)

[四组对照与取舍理由](docs/takes.md) · [爆发夜的钢珠](docs/takes.md#a01) · [尸兄的空中转体](docs/takes.md#b02) · [CJ 拦车](docs/takes.md#c01) · [欢迎会的闪回](docs/takes.md#d04)

下载完整仓库或 [Release ZIP](https://github.com/liujiang2218931557/ai-video-director-skills/releases/latest)，解压后打开 `docs/takes/index.html`，可以并排、单看或逐帧比较。四段均为静音实片。通过 Skills CLI 只安装技能时不会附带这组视频。

## 实拍案例 · 《里昂收租记》的剪辑排查

以下问题均来自《里昂收租记》（前四集累计 **5,017,804** 播放）的真实修片记录：

- **[第三集 · 甩镜里多出一个人（第 252–257 帧）](skills/leon-rent/references/edit.md)**：开头油画里的人物跟着喊，效果好笑便予以保留；后段甩镜时同一角色重复出现造成位置混淆，精准剪去第 252–257 帧。喜剧意外与空间穿帮适用不同取舍标准。
- **[第四集 · 12 个切点误差 ≤1 帧，提包的人怎么还在滑？](skills/leon-rent/references/happywan-walk.md)**：码头试拍 12 个切点全部对准参考节奏，但盯着鞋底与地面缝隙核查时发现落脚后地缝仍在位移。该段最终撤回，排查方法保留在 Skill 中。
- **[对峙反打 · 切之前，观众已经在等谁了？](docs/cut.md)**：初版在观众尚未建立“双方对峙”认知前就切了反打；修订版先给出一侧抬手起势，用 `first_view.py` 遮住后续画面确认预期建立后再切。

<a id="quickstart"></a>

## 一分钟本地实测 · Quick start（0 API 费用）

解压或克隆后，在仓库根目录运行。文字连贯检查仅需 Python 3.10+，无需 API 密钥或模型额度：

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

实跑终端输出（检出跨镜重复演出同一个动作的位置）：

~~~text
[Codex 自检] examples/continuity.txt
文本检查｜Seedance｜2 镜。未核图、音频、实际出片或采用状态。
[省略] 镜头1→2「跑到桥头」接「已经站在桥头」。若想跳过路程，前镜收在动身或决定，后镜直接给新处境。若抵达有戏，保留它，核下一镜是否接着发生新变化。
~~~

[样本](examples/continuity.txt)中女孩先「跑到桥头」，切过去又「已经站在桥头」。若戏点在于她要拦谁，前镜收在听见汽笛冲出去即可；若艰难抵达本身有戏，则留住抵达、把下一镜交给反应。脚本只负责标出值得复核的两行，剪辑决定由创作者掌握。

## 从你正在做的事开始

| 我想做什么 | 从哪里开始 |
|---|---|
| 写可灵 Kling 的动作戏，想保留角色动势 | [可灵整场稿、逐镜稿与补拍](skills/ai-video-director-codex/references/3_分镜/Kling.md) · [动势衔接](skills/ai-video-director-codex/references/3_分镜/镜头手法.md#快慢动势与省略剪辑) |
| 用即梦 Seedance 写多人分镜，怕站位越切越乱 | [空间底稿和分镜提示词](skills/ai-video-director-codex/references/3_分镜/Seedance.md) |
| 拿一段自己的故事试分镜 | [按任务选一个入口](skills/video-by-task/SKILL.md) |
| 检查前后两镜有没有把同一个动作演两遍 | [运行本地检查](#quickstart) |
| 看片时感觉切太快，想找出哪一拍没看清 | [遮住结果，检查切点](docs/cut.md) |
| 改一版已经剪好的片子，保住选定的表演和原声 | [接着上一版改](skills/ai-video-director-codex/references/4_剪辑/接着上一版改.md) |

## 可灵 Kling · 从整场描述到逐镜补拍

同一个故事，父亲伸手等孩子扑进怀里，孩子却绕过他去抱狗。哪一帧让狗出现，决定观众是跟着父亲猜错，还是先替他尴尬。

[可灵实操指南](skills/ai-video-director-codex/references/3_分镜/Kling.md) · [整场许愿稿](skills/ai-video-director-codex/examples/kling-scene.txt) · [三镜分镜稿](skills/ai-video-director-codex/examples/kling-shots.txt)

这两份是可离线检查的文字示例，未调用生成服务。投稿、生成及付费须按所在平台实际条件另行确认。

## 让 AI 助手试一次

在 AI 助手（Codex / Cursor / Antigravity 等）中打开仓库目录，先让它读 [video-by-task](skills/video-by-task/SKILL.md)，然后提问：

> 用 video-by-task 看 examples/continuity.txt。一次让观众担心她赶不上，一次让观众好奇她在拦谁。两版分别说清楚你省了哪段、把时间留给了谁。只讨论文本，不生成视频。

### 通过 Skills CLI 安装

需 [Vercel Skills CLI](https://github.com/vercel-labs/skills) 和 Node.js 22.20+。第一行查看四个模块，第二行复制到当前项目（遇到同名技能先备份；仅试用本地脚本可跳过）：

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills -a codex -p --skill "*" --copy
~~~

安装后从 `$video-by-task` 开始，具体技术问题可点名 `$ai-video-director-codex`。纯讨论与文字试排不触发生图、投稿或扣费。

### 手动安装（通用：Cursor / Antigravity / 其他支持 `SKILL.md` 的助手）

将 `skills/` 下需要的模块（保留目录名与相邻关系）复制到宿主技能目录（如 `.agents/skills/`、`.codex/skills/` 等），用前备份旧版；也可直接让支持读取本地文件的助手从对应 `SKILL.md` 开始：

| 模块 | 使用场景 |
|---|---|
| [video-by-task](skills/video-by-task/SKILL.md) | **推荐入口**，与导演模块一起装，按当前环节选读，减少上下文冗余 |
| [ai-video-director-codex](skills/ai-video-director-codex/SKILL.md) | **核心导演模块**：剧本、分镜、白模、剪辑、复盘与离线检查脚本 |
| [ai-video-story-cases](skills/ai-video-story-cases/SKILL.md) | 可选的编剧对照案例，说明改动原因与适用边界 |
| [leon-rent](skills/leon-rent/SKILL.md) | 可选的单项目实战案例（《里昂收租记》），仅在研究连载决策维护时启用 |

## 离线视频审片工具 · FFmpeg & Python

截取切点前的一小段画面，在下一拍出现之前核对观众已经看到的线索（需 PATH 中有 `FFmpeg` / `ffprobe`，或设置环境变量 `FFMPEG` / `FFPROBE`）：

~~~sh
python -B skills/ai-video-director-codex/scripts/first_view.py source.mp4 before.mp4 --start 72 --before 144
~~~

截取第 72 至 143 帧（零起算），仅接受恒定帧率片段，默认保留首条音轨（另有 `--mute`）。仓库内还包含 `cut_check.py`、`find_flash_frames.py`、`beat_cut.py`、`rebuild_from_cut.py`、`pixel_previz` 等离线工具，完整说明见[脚本用法](skills/ai-video-director-codex/references/脚本用法.md)，图像分析可选依赖通过 `python -m pip install -r requirements.txt` 安装。

<details>
<summary>环境要求、安全边界与脚本须知（点击展开）</summary>

- 仓库仅附四段选片对照及预览图，不提供完整原片、工程、音轨、字体、模型、账号或第三方平台权益。请仅对有权处理的素材操作，并输出到新路径。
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

安装 FFmpeg、ffprobe 后可运行全部 7 项测试（未安装时首看截断测试自动跳过）。欢迎提交最小复现，尤其是程序误报但你认为该保留的剪法。

## 这套工具是怎么一起做出来的

**六酱**发起并维护这个项目，主导导演方法设计，在 5,585 万+ 播放的真实作品拍摄与剪辑中验证每次改动，决定哪些实战经验值得沉淀进 Skill。

**ChatGPT** 与 **Codex** 参与分镜共创、改片复盘，协助将实战经验抽象为可复用的判断方法，并开发离线检查脚本、单元测试与打包发布流程。

**Gemini（哈基米）** 参与剧本创意碰撞、喜剧节奏设计、留存数据复盘与开源文档结构梳理。

## 授权

项目维护与署名归属为六酱（Liujiang）。按内容类型适用以下许可。

| 内容 | 适用许可 |
|---|---|
| 程序代码、脚本、测试、配置示例、钩子和文档中的可执行代码块 | [GNU GPL 第 3 版](LICENSE)（仅此版本，`GPL-3.0-only`） |
| 原创文档，包括 README 和各模块 SKILL.md 中的原创文字 | [知识共享 署名-相同方式共享 4.0 国际](LICENSES/CC-BY-SA-4.0.txt)（`CC-BY-SA-4.0`） |

[主页截图](docs/douyin-profile.png)与[作品封面截图](docs/douyin-pinned.png)以及 [四段静音对照及其预览帧](docs/takes.md) 仅供展示与选片分析，均不在上述两项许可范围内，相关权利归各自权利人。

以上许可仅覆盖作者有权授权的内容。许可协议文本沿用各自条款。案例提及的第三方作品、角色、名称、标志、引用片段、软件、字体、模型和媒体素材均保留各自权利。仓库未提供完整原片、服务凭据或第三方模型访问权限。
