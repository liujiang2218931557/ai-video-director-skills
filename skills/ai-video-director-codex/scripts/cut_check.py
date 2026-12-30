# -*- coding: utf-8 -*-
"""切点体检（11/12）：把一条粗剪的每个切点拎出来，切点前两帧｜后两帧拼成总览图，标出可能"看着跳"的：
  闪帧候选  1–2 帧的小段：可能是剪映切点残留（上个镜头多留的、下个镜头先闪的），也可能是故意插的快切，看图确认
  剪掉一截  同一个原片镜头中间被剪掉了一段又接上（真正的跳剪，人会"瞬移"）——要给原片才查得出
  往回接    同一个原片镜头往回接（动作重复一遍）——要给原片
  画面很像  切点两边构图、景别几乎一样，只是人挪了一点，容易看成跳帧（换了人说话、正反打不算问题，自己看图判断）
  动势断了  一边在大动、一边几乎静止（快动作切到定格、定格切到快动作），不一定错，看图判断
没标的切点＝这几项都没检出候选，不等于一定没问题，还要结合画面和声音看；看了几十遍觉得每个都跳，先看这张图，标出来的优先查。
用法（用 Python 3 的 python，别加 -I）：
  python cut_check.py 粗剪.mp4 输出.png                      # 只看画面
  python cut_check.py 粗剪.mp4 输出.png --配置 重建配置.json  # 加上原片（和 rebuild_from_cut.py 同一份配置），能查剪掉一截、往回接
切点多时分成几张：输出_1.png、输出_2.png……，同名 .txt 是文字版。"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from _ff import FF  # noqa: E402
from _edl import (MAXSTEP, _key, find_flash, load_cfg, make_plan, match_cached, probe, shot_cuts,  # noqa: E402
                  thumbs)

TW, TH, ROWS_PER_PAGE, LABEL_W = 240, 135, 16, 330


def font(size):
    for f in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def grab(path, idx):
    """把要用的帧取出来（RGB，TW×TH）。
    11/16 改：以前拼一长串 select=eq(n,…)+…，一批 150 帧时 ffmpeg 解析不了表达式、什么都不输出，总览图整张全黑
    （中转女友第2集成片 43 个切点撞上）。现在从头顺序解码一遍，只留要的帧号，取不到就明说。"""
    want = set(i for i in idx if i >= 0)
    out = {}
    if not want:
        return out
    size, last = TW * TH * 3, max(want)
    p = subprocess.Popen([FF, "-v", "error", "-i", str(path), "-vf", f"scale={TW}:{TH}", "-vsync", "0",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    n = 0
    while n <= last:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        if n in want:
            out[n] = np.frombuffer(buf, np.uint8).reshape(TH, TW, 3).copy()
        n += 1
    p.stdout.close()
    p.kill()
    p.wait()
    miss = sorted(want - out.keys())
    if miss:
        print(f"⚠ 总览图有 {len(miss)} 帧没取到（帧号 {miss[:8]}…），这些格子会是黑的", file=sys.stderr)
    return out


def main():
    video, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if outp.suffix.lower() != ".png" or _key(outp) == _key(video):
        sys.exit("第二个参数是要写的总览图，得是一个新的 .png（别填视频本身）")
    cfg = None
    if "--配置" in sys.argv:
        C = load_cfg(sys.argv[sys.argv.index("--配置") + 1])
        cfg = C["cfg"]
    _, _, FPS = probe(video)
    g = thumbs(video)                                   # 64×36 灰度，全片
    N = len(g)
    motion = np.r_[0, np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))]   # motion[i] = 第 i-1 帧到第 i 帧变了多少

    plan, rawcuts = None, {}
    if cfg:
        raws, logdir = C["raws"], C["logdir"]
        stem = cfg.get("名字", C["cut"].stem)
        cache = logdir / f"_{stem}_匹配缓存.npz" if _key(C["cut"]) == _key(video) else outp.with_suffix(".npz")
        cands, best, rawcuts = match_cached(video, raws, cache, cfg.get("比上面几成", 0.75), cfg.get("试镜像", True))
        plan = make_plan(cands, best)
        flash = sorted(find_flash(plan, rawcuts))
        # 只报六酱自己剪的切点：换原片、同一原片跳了一截或往回接、黑场边界。原片里模型自己切的镜头不算（一条里连着用的）
        events = []
        for f in range(1, N):
            p, q = plan[f - 1], plan[f]
            cont = p is not None and q is not None and p[0] == q[0] and p[2] == q[2] and 0 <= q[1] - p[1] <= MAXSTEP
            if not cont and not (p is None and q is None):
                events.append(f)
        groups = []
        for f in flash:                       # 连着的闪帧并成一组
            if groups and f == groups[-1][1]:
                groups[-1][1] = f + 1
            else:
                groups.append([f, f + 1])
        inside = {f for a, b in groups for f in range(a, b + 1)}
        items = [(a, b, "flash") for a, b in groups] + [(c, c, "cut") for c in events if c not in inside]
    else:
        raw_c = sorted(shot_cuts(g, keep_close=True))

        def corr(i, j):
            x, y = g[i].ravel() - g[i].mean(), g[j].ravel() - g[j].mean()
            return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-6))
        clusters = []                         # 相隔 ≤2 帧的切点并成一簇
        for c in raw_c:
            if clusters and c - clusters[-1][-1] <= 2:
                clusters[-1].append(c)
            else:
                clusters.append([c])
        items = []
        for cl in clusters:
            a, b = cl[0], cl[-1]
            if len(cl) == 1:
                items.append((a, a, "cut"))
            elif b < N and corr(a - 1, b) > 0.8:
                continue                      # 两边是同一个画面：中间是闪光、红光这类特效一闪，不是切点
            elif b - a <= 2:
                items.append((a, b, "flash?"))
            else:
                items.append((a, b, "flicker"))
    items.sort()

    rows = []
    for c, e, kind in items:
        tags, bad = [], False
        if kind == "flash":
            tags.append(f"闪帧候选 {e - c} 帧（第 {c}{'' if e - c == 1 else f'–{e - 1}'} 帧）：看图，是残留就把帧号填进配置“闪帧”再重建，故意的快切别填")
            rows.append((c, e, tags, True))
            continue
        if kind == "flash?":
            tags.append(f"疑似闪帧 {e - c} 帧（第 {c}{'' if e - c == 1 else f'–{e - 1}'} 帧），也可能是特效一闪，看图")
            rows.append((c, e, tags, True))
            continue
        if kind == "flicker":
            tags.append(f"连着闪了 {e - c} 帧（第 {c}–{e - 1} 帧），特效、转场还是剪坏了，看图")
            rows.append((c, e, tags, True))
            continue
        a, b = c - 1, c
        if plan and plan[a] and plan[b] and plan[a][0] == plan[b][0] and plan[a][2] == plan[b][2]:
            pa, pb = plan[a][1], plan[b][1]
            between = [x for x in rawcuts.get(plan[a][0], ()) if min(pa, pb) < x <= max(pa, pb)]
            if not between and pb > pa + MAXSTEP:
                _, _, rf = probe(plan[a][0])
                tags.append(f"剪掉一截：同一个原片镜头 {Path(plan[a][0]).name} 第 {pa}→{pb} 帧，中间少了 {(pb - pa) / rf:.2f} 秒")
                bad = True
            elif not between and pb < pa:
                tags.append(f"往回接：同一个原片镜头 {Path(plan[a][0]).name} 第 {pa}→{pb} 帧，动作会重复一遍")
                bad = True
        x, y = g[a].ravel() - g[a].mean(), g[b].ravel() - g[b].mean()
        sim = float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-6))
        if sim > 0.8 and not bad:
            tags.append(f"画面很像（相似度 {sim:.2f}）：构图景别几乎一样，容易看成跳帧")
            bad = True
        mb = motion[max(1, a - 2):a + 1].mean()
        ma = motion[b + 1:b + 4].mean() if b + 1 < N else 0
        if max(mb, ma) > 6 and max(mb, ma) > 4 * (min(mb, ma) + 0.5):
            tags.append(f"动势断了？{'前面在大动、后面几乎静止' if mb > ma else '前面几乎静止、后面在大动'}（看图判断）")
        rows.append((c, c, tags, bad))

    need = []
    for c, e, _, _ in rows:
        need += [c - 2, c - 1, e, e + 1] + list(range(c, e))
    fr = grab(video, [i for i in need if i < N])
    blank = np.zeros((TH, TW, 3), np.uint8)
    F1, F2 = font(20), font(17)
    lines = [f"{video.name}：{N} 帧 {FPS:g}fps，切点 {len(rows)} 个，标出来的 {sum(r[3] for r in rows)} 个"
             + ("（加了原片对照）" if plan else "（只看画面；加 --配置 能查剪掉一截、往回接）")]
    pages = [rows[k:k + ROWS_PER_PAGE] for k in range(0, len(rows), ROWS_PER_PAGE)] or [[]]
    outs = []
    for pi, page in enumerate(pages):
        width = LABEL_W + TW * 4 + 16 + TW * 2
        sheet = Image.new("RGB", (width, max(1, len(page)) * (TH + 6)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for r, (c, e, tags, bad) in enumerate(page):
            y = r * (TH + 6)
            mid = [fr.get(i, blank) for i in range(c, e)]          # 闪帧本身
            before = [fr.get(c - 2, blank), fr.get(c - 1, blank)]
            after = [fr.get(e, blank), fr.get(e + 1, blank)]
            x = LABEL_W
            for im in before:
                sheet.paste(Image.fromarray(im), (x, y)); x += TW
            d.rectangle([x, y, x + 7, y + TH], fill=(230, 60, 60) if bad else (90, 90, 90)); x += 8
            for im in mid:
                sheet.paste(Image.fromarray(im), (x, y))
                d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(255, 60, 60), width=4); x += TW
            if mid:
                d.rectangle([x, y, x + 7, y + TH], fill=(230, 60, 60)); x += 8
            for im in after:
                sheet.paste(Image.fromarray(im), (x, y)); x += TW
            col = (255, 110, 110) if bad else (200, 200, 200)
            d.text((10, y + 6), f"#{rows.index((c, e, tags, bad)) + 1}  {c / FPS:.2f}s  第 {c} 帧", font=F1, fill=col)
            ty = y + 36
            for t in (tags or ["正常"]):
                for k in range(0, len(t), 17):
                    d.text((10, ty), t[k:k + 17], font=F2, fill=col if tags else (130, 200, 130)); ty += 21
            lines.append(f"#{rows.index((c, e, tags, bad)) + 1}\t{c / FPS:.2f}s\t第 {c} 帧\t" + ("；".join(tags) or "正常"))
        p = outp if len(pages) == 1 else outp.with_name(f"{outp.stem}_{pi + 1}{outp.suffix}")
        sheet.save(p)
        outs.append(p)
    outp.with_suffix(".txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print("总览图", *outs, sep="\n  ")


if __name__ == "__main__":
    main()
