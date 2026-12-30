# -*- coding: utf-8 -*-
"""原片重建（rebuild_from_cut.py）和切点体检（cut_check.py）共用的底子（11/12）：
- match：粗剪逐帧去原片里找最像的那帧（64×36 灰度、只比上面 3/4 避开烧进去的字幕、可试镜像）
- raw_cuts：原片自己的镜头切点（豆包一条 30 秒里有好几镜）
- make_plan：排成逐帧计划 [(原片, 帧号, 镜像) 或 None=黑场]，同一段里不倒退
- find_flash：剪映切点残留（1–2 帧的小段，包括跨原片镜头切点的那 1 帧）
- find_slow：剪映靠重复帧放慢的段（一顿一顿的），给补帧用
要 numpy、PIL：用 Python 3 的 python。"""
import json
import subprocess

import numpy as np

from _ff import FF, FP

TW, TH = 64, 36
MAXSTEP = 8   # 原片帧号一帧最多往前跳几帧还算连着（剪映提速 2.5 倍、30fps 原片出 24fps 都在这以内）


def probe(path):
    r = json.loads(subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate", "-of", "json", str(path)],
                                  capture_output=True, text=True).stdout)["streams"][0]
    a, b = r["r_frame_rate"].split("/")
    return int(r["width"]), int(r["height"]), float(a) / float(b)


def thumbs(path, color=False, w=TW, h=TH):
    fmt = "rgb24" if color else "gray"
    raw = subprocess.run([FF, "-v", "error", "-i", str(path), "-vf", f"scale={w}:{h}:flags=area,format={fmt}",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8)
    return (a.reshape(-1, h, w, 3) if color else a.reshape(-1, h, w)).astype(np.float32)


def _norm(f):
    x = f.reshape(len(f), -1)
    x = x - x.mean(1, keepdims=True)
    return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-6)


def shot_cuts(t, keep_close=False):
    """一串缩略图里的镜头切点（新镜头从这一帧开始）。暗调片子也能用：看相邻帧差有没有比附近突然大很多。
    keep_close=True 时挨着的切点也留着（查闪帧要用）。"""
    d = np.abs(np.diff(t, axis=0)).mean(axis=(1, 2))
    med = np.array([np.median(d[max(0, i - 12):i + 12]) for i in range(len(d))])
    c = (np.nonzero((d > 9) & (d > 3.5 * med + 3))[0] + 1).tolist()
    if keep_close:
        return set(c)
    # 挨着的几个"切点"是闪光、红光这类特效一闪，不是换镜头：两边都至少 3 帧才算
    return {x for k, x in enumerate(c) if (k == 0 or x - c[k - 1] >= 3) and (k == len(c) - 1 or c[k + 1] - x >= 3)}


def match(cut, raws, top=0.75, mirror=True, log=print):
    """返回 cands=[(原片路径, 镜像)]、best=(N,3) [候选号, 原片帧号, 相似度]、rawcuts={原片: 切点集合}"""
    rows = max(1, int(round(TH * top)))
    V = _norm(thumbs(cut)[:, :rows])
    n = len(V)
    cands, rawcuts = [], {}
    best_s = np.full(n, -1.0)
    bi, bj = np.zeros(n, int), np.zeros(n, int)
    for p in raws:
        t = thumbs(p)
        rawcuts[str(p)] = shot_cuts(t)
        for m in ([False, True] if mirror else [False]):
            C = _norm((t[:, :, ::-1] if m else t)[:, :rows])
            S = V @ C.T
            j = S.argmax(1)
            s = S[np.arange(n), j]
            upd = s > best_s
            best_s[upd] = s[upd]
            bi[upd] = len(cands)
            bj[upd] = j[upd]
            cands.append((str(p), m))
        log(f"  比完 {p}（{len(t)} 帧，原片里 {len(rawcuts[str(p)]) + 1} 个镜头）")
    return cands, np.stack([bi, bj, best_s], 1), rawcuts


def match_cached(cut, raws, cache, top=0.75, mirror=True, rematch=False):
    """match 加缓存：粗剪和原片的大小、修改时间都没变，就直接用上次的结果。"""
    from pathlib import Path
    cut, raws, cache = Path(cut), [Path(r) for r in raws], Path(cache)
    sig = json.dumps([[str(p), p.stat().st_size, p.stat().st_mtime] for p in [cut] + raws] + [top, mirror])
    if cache.exists() and not rematch:
        z = np.load(cache, allow_pickle=True)
        if str(z["sig"]) == sig:
            print("用上次的匹配结果（粗剪和原片都没变）")
            return [(c[0], bool(c[1])) for c in z["cands"].tolist()], z["best"], z["rawcuts"].item()
    print("匹配中……")
    cands, best, rawcuts = match(cut, raws, top, mirror)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache,cands=np.array(cands, dtype=object), best=best, rawcuts=np.array(rawcuts, dtype=object), sig=sig)
    return cands, best, rawcuts


def _key(p):
    """比路径用：绝对路径、Windows 不分大小写"""
    import os
    from pathlib import Path
    return os.path.normcase(str(Path(p).resolve()))


def load_cfg(cfg_path):
    """读重建配置（rebuild_from_cut.py 和 cut_check.py 共用，同一份配置在哪个目录跑都解析成同样的路径）：
    相对路径一律按**配置文件所在目录**算（原片按原片目录算）；记录目录默认就是配置所在目录，没有就建。
    返回 dict：cfg、base、cut、rawdir、raws、logdir、R（解析路径的函数 R(x, 基准目录=base)）"""
    from pathlib import Path
    cfg_path = Path(cfg_path).resolve()
    base = cfg_path.parent
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    def R(x, b=base):
        p = Path(x)
        return (p if p.is_absolute() else Path(b) / p).resolve()

    cut = R(cfg["粗剪"])
    rawdir = R(cfg["原片目录"]) if cfg.get("原片目录") else cut.parent
    raws = [R(r, rawdir) for r in cfg["原片"]]
    logdir = R(cfg.get("记录目录") or ".")
    logdir.mkdir(parents=True, exist_ok=True)
    return dict(cfg=cfg, base=base, cut=cut, rawdir=rawdir, raws=raws, logdir=logdir, R=R)


def check_outputs(inputs, outputs):
    """导演的原件不动：要写的文件不许是任何一个输入（粗剪、原片、补拍、特效图）。撞了返回说明，没撞返回空列表。"""
    ins = {_key(p): p for p in inputs}
    return [f"要写的 {o} 就是输入文件 {ins[_key(o)]}，不能覆盖" for o in outputs if o is not None and _key(o) in ins]


def make_plan(cands, best, black=0.5):
    """逐帧计划。同一原片、往前走 0–4 帧算连着；倒退 4 帧以内当匹配抖动，不往回取（取到目前为止最大的帧号）。
    相似度均值低于 black 的段当黑场（纯黑帧归一化后全 0）。"""
    ci, src, sc = best[:, 0].astype(int), best[:, 1].astype(int), best[:, 2]
    N = len(best)
    plan = [None] * N
    i = 0
    while i < N:
        k = i + 1
        while k < N and ci[k] == ci[i] and -4 <= src[k] - src[k - 1] <= MAXSTEP:
            k += 1
        if sc[i:k].mean() >= black:
            path, mir = cands[ci[i]]
            last = -1
            for f in range(i, k):
                last = max(last, int(src[f]))
                plan[f] = (path, last, mir)
        i = k
    return plan


def segments(plan, rawcuts=None):
    """把计划切成段 [(起, 止不含)]：换原片、跳帧超过 MAXSTEP、黑场边界、原片自己的镜头切点，都算新段。"""
    rawcuts = rawcuts or {}
    segs, a = [], 0
    for f in range(1, len(plan) + 1):
        if f < len(plan):
            p, q = plan[f - 1], plan[f]
            same = (p is None and q is None) or (
                p is not None and q is not None and p[0] == q[0] and p[2] == q[2] and 0 <= q[1] - p[1] <= MAXSTEP
                and not any(p[1] < c <= q[1] for c in rawcuts.get(q[0], ())))
            if same:
                continue
        segs.append((a, f))
        a = f
    return segs


def find_flash(plan, rawcuts=None, maxlen=2):
    """闪帧**候选**：夹在两段中间、只有 1–2 帧的小段。剪映切点残留（上个镜头多留的、下个镜头先闪的、跨原片镜头切点的
    那一两帧）会在这里，但导演故意插的 1–2 帧快切也会在这里，程序分不出来——只出候选，看图确认后再替换（六酱 11/12）。"""
    segs = segments(plan, rawcuts)
    out = []
    for k, (a, b) in enumerate(segs):
        if 0 < k < len(segs) - 1 and b - a <= maxlen:
            out.extend(range(a, b))
    return out


def find_slow(plan, rawcuts=None, win=24, thr=0.96):
    """剪映放慢的段：原片帧号一秒里平均走不到 thr 帧、还有重复帧。定格（连着 4 帧以上不动）不算。
    返回 [(粗剪起, 粗剪止含, 原片起, 原片止)]"""
    out = []
    for a, b in segments(plan, rawcuts):
        if plan[a] is None or b - a < 8:
            continue
        s = np.array([plan[f][1] for f in range(a, b)])
        st = np.diff(s)
        L = len(st)
        slow = np.zeros(L, bool)
        for i in range(L):
            w = st[max(0, i - win // 2):i + win // 2]
            slow[i] = w.mean() < thr and (w == 0).sum() >= 2
        i = 0
        while i < L:
            if not slow[i]:
                i += 1
                continue
            j = i
            while j < L and slow[j]:
                j += 1
            # 收紧到第一个和最后一个重复帧附近（窗口会往两边多铺半秒）
            z = np.nonzero(st[i:j] == 0)[0]
            if len(z) == 0:
                i = j
                continue
            p, q = i + max(0, z[0] - 2), i + min(j - i - 1, z[-1] + 2)
            if p <= win // 2:                 # 离段头段尾不到半秒：剪映是整段变速，铺到头
                p = 0
            if q >= L - 1 - win // 2:
                q = L - 1
            fa, fb = a + p, a + q + 1
            m, n = s[q + 1] - s[p] + 1, fb - fa + 1
            run = max((len(x) for x in "".join("0" if v == 0 else "1" for v in st[p:q + 1]).split("1")), default=0)
            if n >= 12 and m >= 4 and 0.25 <= m / n < 0.97 and run < 4:
                if out and fa <= out[-1][1]:          # 同一段里两块挨着的合成一块
                    fa, sa = out[-1][0], out[-1][2]
                    out.pop()
                else:
                    sa = int(s[p])
                out.append((int(fa), int(fb), sa, int(s[q + 1])))
            i = j
    return out
