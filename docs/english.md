# AI Video Director Kit

[Overview and production example](../README.md) · [Creator reach and sources](reach.md)

**Portfolio** · [抖音 Douyin](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [B 站 Bilibili](https://space.bilibili.com/414616291)

**Case study.** In episode three of a comedy short, a character sees a hand reach for a weapon. He recoils, notices an egg and laughs. The hand lifts the egg. He rolls away. Cutting the brief laugh would erase the reversal. That kind of editing decision is what the [story guide](../skills/leon-rent/references/play.md) helps creators examine.

Liujiang (六酱) maintains this toolkit for AI-assisted short films. The four skill directories hold production guidance and examples in Chinese. Two standalone tools let you test specific claims from a storyboard or a cut without uploading a project.

## 1. Did the previous shot already finish that action?

From the extracted repository root, run with Python 3.10 or later.

~~~sh
python -X utf8 -B skills/ai-video-director-codex/hooks/prompt_selfcheck_codex.py scan examples/continuity.txt
~~~

Look for **[省略]** in the Chinese output. In the sample, a girl runs all the way to the bridge. The next shot shows her already there. If the pursuit matters, stay on her arrival and cut to her reaction. If the person she is chasing matters, cut on her decision to run and show who she finds. The heuristic flags a possible overlap. It cannot see the footage.

## 2. Does the viewer have enough information to anticipate the next shot?

With FFmpeg and ffprobe on PATH, use your own constant-frame-rate clip containing at least 144 frames. Choose a new output filename.

~~~sh
python -B skills/ai-video-director-codex/scripts/first_view.py source.mp4 before.mp4 --start 72 --before 144
~~~

Only frames 72 through 143 are shown, using zero-based indexing. Watch this extract before seeing the reveal. In the [cut study](cut.md), the dark fighter raises a guard. The reverse shot starts before the white fighter responds. The timing of the charge stays the same in both versions.

## Install and test

Open the repo with a local agent and point it at [video-by-task](../skills/video-by-task/SKILL.md). To install permanently, copy the directories inside skills to your host’s skill directory, keeping them as siblings. The director module and router work together. Story cases and the episodic case study are optional. Back up existing names first. No hooks are installed automatically.

~~~sh
python -X utf8 -B -m unittest discover -s tests -v
~~~

The frame test skips when FFmpeg or ffprobe is unavailable. Optional tools for image analysis use the packages in [requirements.txt](../requirements.txt). The separate Windows image helper calls Codex CLI and can send inputs externally. Neither demo calls that helper.

Maintained by 六酱 with assistance from Claude, GPT and Codex. [Licensing](../LICENSE) covers code under GPL-3.0-only and original writing under CC BY-SA 4.0. Third-party works referenced in the case studies retain their respective rights.
