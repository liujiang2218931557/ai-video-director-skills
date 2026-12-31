# AI Video Director Kit

**Co-created by Liujiang (六酱) and ChatGPT**

[Project overview](../README.md) · [Creator reach and sources](reach.md)

**Creator portfolio** · [六酱 on Douyin · ID 20821991446](https://www.douyin.com/user/MS4wLjABAAAA6FX1EoF6qmqPOjRUXwt_uK-f4NNx8cXQHnolUvZQx3uGEc5ybsJZfwSmZVmvzUxO) · [Bilibili · 天不生我六酱](https://space.bilibili.com/414616291)

[View three pinned videos and profile stats](../README.md) · [How the figures were counted](reach.md)

Liujiang (六酱) maintains this toolkit for AI-assisted short films. The four skill directories hold production guidance and examples in Chinese. Two standalone tools let you test specific claims from a storyboard or a cut without uploading a project.

## Install the four Agent Skills for Codex

Use [Vercel Skills CLI](https://github.com/vercel-labs/skills) with Node.js 22.20+ from a new project directory. The first command lists the modules. The second copies them into the project. Back up any existing skills with matching names. Skip this step to use the two offline tools from the downloaded repository.

~~~sh
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit --list
npx skills@1.13.1 add liujiang2218931557/ai-video-director-kit -a codex -p --skill "*" --copy
~~~

Start with `$video-by-task`. For Kling or Seedance storyboard prompts, shot continuity and editorial decisions, use `$ai-video-director-codex`. The production guides are in Chinese. Rendering requires a separate video service.

[Episode 4 production notes](../skills/leon-rent/references/happywan-walk.md) show how a rejected take matched twelve reference cuts within a frame, yet still showed foot sliding. The director checked the planted foot against a seam in the pavement. A timing check alone would have missed it.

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

## Manual setup and tests

Open the repo with a local agent and point it at [video-by-task](../skills/video-by-task/SKILL.md). To install permanently, copy the directories inside skills to your host’s skill directory, keeping them as siblings. The director module and router work together. Story cases and the episodic case study are optional. Back up existing names first. No hooks are installed automatically.

~~~sh
python -X utf8 -B -m unittest discover -s tests -v
~~~

The frame test skips when FFmpeg or ffprobe is unavailable. Optional tools for image analysis use the packages in [requirements.txt](../requirements.txt). The separate Windows image helper calls Codex CLI and can send inputs externally. Neither demo calls that helper.

## Creative credits

**Liujiang (六酱)** started and maintains the project. He develops the directing methods, tests them in production and decides which lessons belong in the skills.

**ChatGPT** helped design shots, review edits and turn production experience into reusable guidance. **Codex** helped implement, test and package the tools.

In [one reverse-shot test](cut.md), Liujiang spotted that the cut came before viewers could recognize the standoff. We let one fighter raise a guard first, then cut when the viewer had a reason to look for the other fighter’s response.

## Licensing

Please credit the project maintainer, 六酱 (Liujiang).

| Material | License |
|---|---|
| Code, scripts, tests, configuration examples, hooks and executable code blocks in documentation | [GNU GPL version 3 only](../LICENSE) (`GPL-3.0-only`) |
| Original documentation, including original prose in the README and SKILL.md files | [Creative Commons Attribution-ShareAlike 4.0 International](../LICENSES/CC-BY-SA-4.0.txt) (`CC-BY-SA-4.0`) |

The [profile screenshot](douyin-profile.png) and [video cover screenshot](douyin-pinned.png) are displayed solely to identify the creator’s portfolio. Both are excluded from these licenses. All rights in those images remain with their respective holders.

These licenses apply only to material the licensor is entitled to license. License texts retain their own terms. No rights to third-party franchises, names, characters, logos, excerpts, software, fonts, models or media are granted. The repository includes no project footage, service credentials or access to third-party models.
