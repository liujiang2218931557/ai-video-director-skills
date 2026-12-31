# AI Video Director Skills

<p align="center">
  <img src="https://img.shields.io/badge/Creator_Plays-55.86M-2f54eb?style=flat-square" alt="55.86M Creator Plays">
  <img src="https://img.shields.io/badge/Offline_Checks-Python_%2B_FFmpeg_(0_API)-389e0d?style=flat-square" alt="Offline Checks Python + FFmpeg">
  <img src="https://img.shields.io/badge/Models-Kling_%7C_Seedance_%7C_HappyWan-595959?style=flat-square" alt="Kling Seedance HappyWan">
  <img src="https://img.shields.io/badge/Agents-Codex_%7C_Cursor_%7C_Antigravity-595959?style=flat-square" alt="Codex Cursor Antigravity">
</p>

A production-tested suite of four Agent Skills (`SKILL.md`) and 14 offline Python / FFmpeg utilities for AI short films, micro-dramas, and motion comics. Built for **Kling, Seedance, and HappyWan** across **Codex, Cursor, Antigravity**, and any `SKILL.md`-compatible agent. Local continuity checks and frame-level cut audits require zero API keys or model credits.

**Co-created by Liujiang (六酱), ChatGPT and Gemini (Hakimi)** · [Chinese README (中文主页)](../README.md) · [Creator reach & methodology](reach.md)

**Creator portfolio** · [六酱 on Douyin · ID 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [Bilibili · 天不生我六酱](https://space.bilibili.com/414616291)

[Four A/B clips](takes.md) · [Kling field guide in Chinese](../skills/ai-video-director-codex/references/3_分镜/Kling.md)

## Creator Reach (as of 2026-12-29)

| Metric | Figure | Scope |
|:---|:---|:---|
| **Combined Video Plays** | **55,858,028 (55.86M)** | Douyin 55 exported videos (`50,215,405`) + Bilibili lifetime (`5,642,623`) |
| **Top 3 Pinned Videos (Douyin)** | **3.129M / 7.569M / 8.388M** | Profile snapshot (2026-12-31): 81K followers, 1.984M likes |
| ***Leon Collects Rent* Ep 1–4 (Douyin)** | **5,017,804 (5.02M)** | Ep 1 `1,170,543` · Ep 2 `3,092,872` · Ep 3 `594,266` · Ep 4 `160,123` |
| **Combined Followers** | **~93.5K** | Douyin ~80.4K + Bilibili 13,107 (not deduplicated) |

<sub>Creator-reported totals include 47 public and eight visibility-restricted Douyin videos. These figures describe the creator’s audience. Full breakdown and screenshots in [reach.md](reach.md) and [README.md](../README.md).</sub>

## Core Philosophy: 4 Model-Agnostic Directing First Principles

Video generation syntax changes every few months; directing fundamentals do not. The core manual ([SKILL.md](../skills/ai-video-director-codex/SKILL.md)) encodes four operational axioms backed by local verification code:

1. **Two Root Axioms**: *"The model only sees the inputs passed this time; the viewer only knows what the current visuals and audio have revealed."* Diagnose new model failures from these two roots instead of memorizing static bans.
2. **Hide the Reveal Before Locking the Cut**: Before finalizing timing, mask the next beat (`first_view.py`) and watch only the preceding frames—verify whether the viewer already has a reason to anticipate the next shot.
3. **The Rule of Ellipsis Editing**: *"Skip the process only when the viewer can fill it in AND is not waiting to see it; if the viewer can predict the outcome yet wants to witness it happen, keep it."*
4. **Forward Pass for Drop-Offs, Backward Pass for Setup, Preserve Momentum Across Cuts**: Read forward to locate the first stalled or confusing beat; trace backward from the payoff to verify setup; carry physical momentum across edits—and if broken intentionally, know what effect was gained.

## Approach Comparison

| Dimension | Single-Clip Prompting | This Toolkit (Directing + Offline Audit Loop) |
|---|---|---|
| **Primary focus** | Visual adjectives and camera keywords per clip | Cross-shot causality, spatial blocking, momentum continuity, viewer expectation |
| **Verification** | Spend generation credits on trial and error | **0 API cost Python continuity scanner** + **FFmpeg frame-accurate cut auditor** + 5 unit tests |
| **Source of rules** | Generic style templates | Frame-level production postmortems (e.g., removing frames 252–257 ghosting; rejecting foot-sliding takes) |
| **Portability** | Often coupled to one paid API gateway | Plain local Markdown & Python scripts; works with Kling, Seedance, HappyWan & any `SKILL.md` host |

## Which take made the cut?

The same character waves in both takes. Which driver actually has to brake? On the left, CJ stays on the sidewalk. On the right, the edit puts us inside the car as he steps into its path.

[![Two possible positions for CJ, seen from the sidewalk and from the car](takes/c01.jpg)](takes.md#c01)

[All four clips and edit notes](takes.md) · [Bullet time](takes.md#a01) · [Rotation in a kick](takes.md#b02) · [Skipping the walk](takes.md#c01) · [A more focused flashback](takes.md#d04)

For side-by-side playback or frame stepping, extract the [full release ZIP](https://github.com/liujiang2218931557/ai-video-director-skills/releases/latest) and open `docs/takes/index.html`. All four clips are silent. Installing only the skills via CLI omits the portfolio clips.

## Kling workflow

[The Chinese guide](../skills/ai-video-director-codex/references/3_分镜/Kling.md) covers scene descriptions, storyboard timing, visual references and targeted retakes. Compare a [single scene brief](../skills/ai-video-director-codex/examples/kling-scene.txt) with a [three-shot version](../skills/ai-video-director-codex/examples/kling-shots.txt). Both briefs are text exercises. The local checker recognizes Kling and checks explicit timing where available. It cannot verify reference bindings or generate footage.

## Install the four Agent Skills (Codex / Cursor / Antigravity / Any `SKILL.md` Host)

Use [Vercel Skills CLI](https://github.com/vercel-labs/skills) with Node.js 22.20+ from a new project directory. The first command lists the modules; the second copies them into the project. Back up any existing skills with matching names, or skip this step to run the offline tools directly from the repository.

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-skills -a codex -p --skill "*" --copy
~~~

Start with `$video-by-task`. For Kling or Seedance storyboard prompts, shot continuity, and editorial decisions, use `$ai-video-director-codex`. Note: the production guides and regex continuity rules inside `skills/` are written in Chinese; rendering requires your own video model service.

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

All 7 tests run when `FFmpeg` and `ffprobe` are installed (the frame test skips automatically if unavailable). Optional tools for image analysis use the packages in [requirements.txt](../requirements.txt). The separate Windows image helper calls Codex CLI and can send inputs externally; neither demo calls that helper.

## Creative credits

**Liujiang (六酱)** started and maintains the project. He develops the directing methods, validates them on 55.86M+ view productions, and decides which lessons belong in the skills.

**ChatGPT** and **Codex** helped design shots, review edits, turn production experience into reusable guidance, and build, test, and package the offline tools.

**Gemini (Hakimi / 哈基米)** contributed to script ideation, comedy pacing, retention postmortems, and open-source documentation structure.

## Licensing

Please credit the project maintainer, 六酱 (Liujiang).

| Material | License |
|---|---|
| Code, scripts, tests, configuration examples, hooks and executable code blocks in documentation | [GNU GPL version 3 only](../LICENSE) (`GPL-3.0-only`) |
| Original documentation, including original prose in the README and SKILL.md files | [Creative Commons Attribution-ShareAlike 4.0 International](../LICENSES/CC-BY-SA-4.0.txt) (`CC-BY-SA-4.0`) |

The [profile screenshot](douyin-profile.png) and [video cover screenshot](douyin-pinned.png) are displayed solely to identify the creator’s portfolio. These screenshots, the [four silent comparisons and their preview frames](takes.md) are excluded from both licenses. All rights in those visuals remain with their respective holders.

These licenses apply only to material the licensor is entitled to license. License texts retain their own terms. No rights to third-party franchises, names, characters, logos, excerpts, software, fonts, models or media are granted. The repository includes no full source footage, service credentials or access to third-party models.
