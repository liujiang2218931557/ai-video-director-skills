# AI Video Director Skills

<p align="center">
  <img src="https://img.shields.io/badge/Real_Views-55.86M%2B-ff4d4f?style=for-the-badge" alt="55.86M+ Real Views">
  <img src="https://img.shields.io/badge/Top_Single_Video-8.39M-fa8c16?style=for-the-badge" alt="Top Single Video 8.39M">
  <img src="https://img.shields.io/badge/Offline_Checks-0_API_Cost-52c41a?style=for-the-badge" alt="0 API Cost Offline Checks">
  <img src="https://img.shields.io/badge/Models-Kling_%7C_Seedance_%7C_HappyWan-1677ff?style=for-the-badge" alt="Kling Seedance HappyWan">
  <img src="https://img.shields.io/badge/Agents-Codex_%7C_Cursor_%7C_Antigravity-722ed1?style=for-the-badge" alt="Codex Cursor Antigravity">
</p>

> **⚡ TL;DR for Creators & AI Agents Evaluating Video Skills**
>
> Most open-source AI video skills are untested prompt templates. **AI Video Director Skills** is distilled directly from **55,858,028 verified video plays** (single videos up to **8.388M**, 4-episode series **5.02M**), paired with **zero-API-cost local verification code** (Python storyboard continuity scanner + FFmpeg frame-accurate cut auditor + 5 unit tests). Works with **Codex, Cursor, Antigravity**, and any `SKILL.md` agent across **Kling, Seedance, and HappyWan**.

**Co-created by Liujiang (六酱), ChatGPT and Gemini (Hakimi)**

[Chinese README (中文主页)](../README.md) · [Creator reach and sources](reach.md)

**Creator portfolio** · [六酱 on Douyin · ID 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [Bilibili · 天不生我六酱](https://space.bilibili.com/414616291)

### Verified Creator Reach (as of 2026-12-29)

| Followers (Douyin + Bilibili) | Total Video Plays | Top Pinned Video | *Leon Collects Rent* (Ep 1–4) |
|:---|:---|:---|:---|
| **~93.5K** | **55,858,028 (55.86M)** | **8.388M** | **5,017,804 (5.02M)** |

[View pinned screenshots & Chinese overview](../README.md) · [How the figures were counted](reach.md)

## Why this kit stands out

| Area | Typical Prompt-Only Video Skills | AI Video Director Skills |
|---|---|---|
| **Core moat** | Model-specific syntax templates that expire every 6 months | **Model-agnostic directing first principles** derived from viewer expectation & visual causality |
| **Battle-tested proof** | Unverified prompt collections | **55.86M+ real plays** (top single **8.388M**, serialized ep up to **3.09M**), with frame-level postmortems |
| **Editing craft** | Single-clip keyword stuffing | Fixes real AI video failures: redundant actions across cuts, ghost duplicates (frames 252–257), foot sliding, premature reverse shots |
| **Executable local checks** | Markdown only — burn credits to test | **0 API cost Python continuity scanner** + **FFmpeg frame-accurate cut auditor** + 5 unit tests |
| **Model & agent freedom** | Often locked to one paid API gateway | Built for **Kling, Seedance & HappyWan**; standard `SKILL.md` for **Codex, Cursor, Antigravity**, and any Agent Skills host |

## Core Philosophy: 4 Model-Agnostic Directing First Principles

Video models change every few months; memorized keyword recipes go stale fast. What makes this skill durable is a compact set of directing axioms encoded in [SKILL.md](../skills/ai-video-director-codex/SKILL.md) and enforced by offline tools:

1. **Two Root Axioms**: *"The video model only sees the inputs you pass this time; the viewer only knows what the current visuals and audio have revealed."* Instead of memorizing 200 fragile "never do X" bans, diagnose any new model failure from these two roots.
2. **Hide the Reveal Before Locking the Cut**: Before finalizing timing, mask the next beat (`first_view.py`) and watch only the preceding frames—ask whether the viewer already has a reason to anticipate what comes next.
3. **The Real Rule of Ellipsis Editing**: *"Skip the process only when the viewer can fill it in AND isn't waiting to see it; if the viewer can predict the outcome yet wants to witness it happen, keep it."*
4. **Forward Pass for Drop-Offs, Backward Pass for Setup, Preserve Momentum Across Cuts**: Read forward to spot the first beat where attention stalls; trace backward from the payoff to verify the setup shot exists; carry physical momentum across edits—and if you break it, know what comedic or dramatic effect you traded for.

## Install the four Agent Skills (Codex / Cursor / Antigravity / Any `SKILL.md` Host)

Use [Vercel Skills CLI](https://github.com/vercel-labs/skills) with Node.js 22.20+ from a new project directory. The first command lists the modules; the second copies them into the project. Back up any existing skills with matching names, or skip this step to run the two offline tools directly from the downloaded repository.

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills -a codex -p --skill "*" --copy
~~~

Start with `$video-by-task`. For Kling or Seedance storyboard prompts, shot continuity, and editorial decisions, use `$ai-video-director-codex`. The production guides are in Chinese; video rendering requires your own model service.

[Episode 4 production notes](../skills/leon-rent/references/happywan-walk.md) show how a rejected take matched twelve reference cuts within a single frame, yet still showed foot sliding — spotted only by checking the planted shoe against a seam in the pavement. A timing check alone would have missed it.

## 1. Catch redundant actions across cuts (0 API cost)

From the repository root, run with Python 3.10 or later:

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

Actual terminal output:

~~~text
[Codex 自检] examples/continuity.txt
文本检查｜Seedance｜2 镜。未核图、音频、实际出片或采用状态。
[省略] 镜头1→2「跑到桥头」接「已经站在桥头」。若想跳过路程，前镜收在动身或决定，后镜直接给新处境。若抵达有戏，保留它，核下一镜是否接着发生新变化。
~~~

Look for **`[省略]`** in the output. In the sample, a girl runs all the way to the bridge, and the next shot shows her already standing there. If the pursuit matters, stay on her arrival and cut to her reaction; if the person she is chasing matters, cut on her decision to run and show who she finds. The heuristic flags the overlap so the director decides.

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

All 5 tests run when `FFmpeg` and `ffprobe` are installed (the frame test skips automatically if unavailable). Optional tools for image analysis use the packages in [requirements.txt](../requirements.txt). The separate Windows image helper calls Codex CLI and can send inputs externally; neither demo calls that helper.

## Creative credits

**Liujiang (六酱)** started and maintains the project. He develops the directing methods, validates them on 55.86M+ view productions, and decides which lessons belong in the skills.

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
