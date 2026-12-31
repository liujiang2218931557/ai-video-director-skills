# AI Video Director Kit

**55.86M+ real views battle-tested AI Video Director Skills (`SKILL.md`) for short dramas & motion comics** · Co-created by **Liujiang (六酱), ChatGPT and Gemini (Hakimi)**

[Chinese README (中文主页)](../README.md) · [Creator reach and sources](reach.md)

**Creator portfolio** · [六酱 on Douyin · ID 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [Bilibili · 天不生我六酱](https://space.bilibili.com/414616291)

### Verified Creator Reach (as of 2026-12-29)

| Followers (Douyin + Bilibili) | Total Video Plays | Top Pinned Video | *Leon Collects Rent* (Ep 1–4) |
|:---|:---|:---|:---|
| **~93.5K** | **55,858,028 (55.86M)** | **8.388M** | **5,017,804 (5.02M)** |

[View pinned screenshots & Chinese overview](../README.md) · [How the figures were counted](reach.md)

## Why this kit stands out

Most open-source AI video skills are prompt templates untested in real audience retention. Every rule in **AI Video Director Kit** comes directly from fixing real shot failures on multi-million-view short films, backed by **zero-API-cost local verification scripts**:

| Area | Typical Prompt-Only Video Skills | AI Video Director Kit |
|---|---|---|
| **Track record** | Unverified prompt collections | **55.86M+ real views** (single videos up to **8.388M**), with real edit postmortems included |
| **Editing craft** | Single-clip keyword stuffing | Fixes real AI video failures: redundant actions across cuts, broken spatial blocking, foot sliding, premature reverse shots |
| **Offline tooling** | Markdown only — burn credits to test | **Python continuity scanner** (0 API cost) + **FFmpeg frame-accurate preview cutter** + unit test suite |
| **Compatibility** | Often locked to one paid API gateway | Built for **Kling, Seedance & HappyWan**; standard `SKILL.md` works with **Codex, Cursor, Antigravity**, and any Agent Skills host |

Liujiang (六酱) maintains this toolkit for AI-assisted short films. The four skill directories hold production guidance and examples in Chinese. Two standalone tools let you test specific claims from a storyboard or a cut locally without uploading a project.

## Install the four Agent Skills (Codex / Cursor / Antigravity / Any `SKILL.md` Host)

Use [Vercel Skills CLI](https://github.com/vercel-labs/skills) with Node.js 22.20+ from a new project directory. The first command lists the modules; the second copies them into the project. Back up any existing skills with matching names, or skip this step to run the two offline tools directly from the downloaded repository.

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit -a codex -p --skill "*" --copy
~~~

Start with `$video-by-task`. For Kling or Seedance storyboard prompts, shot continuity, and editorial decisions, use `$ai-video-director-codex`. The production guides are in Chinese; video rendering requires your own model service.

[Episode 4 production notes](../skills/leon-rent/references/happywan-walk.md) show how a rejected take matched twelve reference cuts within a single frame, yet still showed foot sliding — spotted only by checking the planted shoe against a seam in the pavement. A timing check alone would have missed it.

## 1. Catch redundant actions across cuts (0 API cost)

From the extracted repository root, run with Python 3.10 or later:

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

Example terminal output:

~~~text
[Codex 自检] examples/continuity.txt
文本检查｜Seedance｜2 镜。未核图、音频、实际出片或采用状态。
[省略] 镜头1→2「跑到桥头」接「已经站在桥头」。若想跳过路程，前镜收在动身或决定，后镜直接给新处境。若抵达有戏，保留它，核下一镜是否接着发生新变化。
~~~

Look for **`[省略]`** in the output. In the sample, a girl runs all the way to the bridge, and the next shot shows her already standing there. If the pursuit matters, stay on her arrival and cut to her reaction; if the person she is chasing matters, cut on her decision to run and show who she finds. The heuristic flags the overlap so the director can decide.

## 2. Check whether the viewer anticipates the next shot (FFmpeg)

With `FFmpeg` and `ffprobe` on `PATH`, run on your own constant-frame-rate clip (at least 144 frames) and choose a new output filename:

~~~sh
python -B skills/ai-video-director-codex/scripts/first_view.py source.mp4 before.mp4 --start 72 --before 144
~~~

Only frames 72 through 143 are shown (zero-based). Watch this extract before seeing the reveal. In the [cut study](cut.md), the dark fighter raises a guard and the reverse shot cuts before the white fighter responds; the timing of the charge stays the same in both versions.

## Manual setup and tests

Open the repo with any local coding agent (Codex, Cursor, Antigravity, etc.) and point it at [video-by-task](../skills/video-by-task/SKILL.md). To install permanently, copy the directories inside `skills/` to your host’s skill directory, keeping them as siblings. The director module and router work together; story cases and the episodic case study are optional. Back up existing names first. No hooks are installed automatically.

~~~sh
python -X utf8 -B -m unittest discover -s tests -v
~~~

The frame test skips when FFmpeg or ffprobe is unavailable. Optional tools for image analysis use the packages in [requirements.txt](../requirements.txt). The separate Windows image helper calls Codex CLI and can send inputs externally; neither demo calls that helper.

## Creative credits

**Liujiang (六酱)** started and maintains the project. He develops the directing methods, validates them on 55M+ view productions, and decides which lessons belong in the skills.

**ChatGPT** and **Codex** helped design shots, review edits, turn production experience into reusable guidance, and build, test, and package the offline tools.

**Gemini (Hakimi / 哈基米)** collaborated on comedy ideation, cross-model script sparring, retention postmortems, and open-source positioning.

In [one reverse-shot test](cut.md), Liujiang spotted that the cut came before viewers could recognize the standoff. We let one fighter raise a guard first, then cut when the viewer had a reason to look for the other fighter’s response.

## Licensing

Please credit the project maintainer, 六酱 (Liujiang).

| Material | License |
|---|---|
| Code, scripts, tests, configuration examples, hooks and executable code blocks in documentation | [GNU GPL version 3 only](../LICENSE) (`GPL-3.0-only`) |
| Original documentation, including original prose in the README and SKILL.md files | [Creative Commons Attribution-ShareAlike 4.0 International](../LICENSES/CC-BY-SA-4.0.txt) (`CC-BY-SA-4.0`) |

The [profile screenshot](douyin-profile.png) and [video cover screenshot](douyin-pinned.png) are displayed solely to identify the creator’s portfolio. Both are excluded from these licenses. All rights in those images remain with their respective holders.

These licenses apply only to material the licensor is entitled to license. License texts retain their own terms. No rights to third-party franchises, names, characters, logos, excerpts, software, fonts, models or media are granted. The repository includes no project footage, service credentials or access to third-party models.
