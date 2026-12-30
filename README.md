# AI Video Director Kit
### 六酱的 AI 短片与漫剧导演工具箱

从分镜到成片，帮你判断哪一拍值得等、哪段动作可以省、切到下一镜时观众已经看懂了什么。四个 Agent Skills，附独立运行的 Python 和 FFmpeg 工具。

**Storyboarding, continuity checks and frame-accurate cut review for AI filmmakers.** Chinese-first guides with an [English quick start](docs/english.md).

**看六酱的成片 · Watch the work**　[抖音 Douyin](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [B 站 Bilibili](https://space.bilibili.com/414616291)

| 作者双平台粉丝 · Followers | 作品播放 · Plays | 《里昂收租记》前四集 · Douyin |
|:---|:---|:---|
| **约 9.35 万** · ~93.5K | **5,585.8 万** · 55.86M | **501.8 万** · 5.02M |

<sub>2026-12-29 · Creator reach only. 抖音 55 条导出作品含 8 条自见，加 B 站历史累计。粉丝未去重，四集播放已包含在总数里。[统计口径与逐集数据](docs/reach.md)</sub>

[下载 v0.1.0](https://github.com/liujiang2218931557/ai-video-director-kit/releases/tag/v0.1.0)　·　[一分钟试用](#quickstart)　·　[English](docs/english.md)　·　[反馈与复现](https://github.com/liujiang2218931557/ai-video-director-kit/issues/new/choose)

## 《里昂收租记》第三集，为什么一颗蛋要拍三次反应？

里昂伸手摸向腰间。城主以为他要掏枪，整个人缩回椅背。

看清是颗金蛋，城主笑了两声。

里昂刚把蛋举起来，城主转身就滚。

**最容易被剪掉的是中间那两声笑。** 要是城主从头怕到尾，观众只看见他躲了一下。让他先放心，下一次抬手才能把笑点打回来。

| 制作时遇到的问题 | 直接看这里 |
|---|---|
| 台词都对，怎么还是不好笑？ | [先看漏掉了谁的反应](skills/leon-rent/references/play.md) |
| 一刀切过去，观众来不及看懂 | [遮住结果，检查切点](docs/cut.md) |
| 人已经到桥头了，下一镜还在重复交代 | [用下面的文本样例跑一次检查](#quickstart) |
| 动作节奏正确，人物走路却在滑 | [逐帧核对承重、落脚与交接](skills/leon-rent/references/happywan-walk.md) |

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

### 长期安装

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

## 授权

[代码及配置 GPL-3.0-only](LICENSES/GPL-3.0-only.txt) · [原创文字 CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)。署名六酱。具体范围见 [LICENSE](LICENSE)。随附的第三方作品名称仅作案例识别，授权不涵盖第三方角色、标志、模型或素材。
