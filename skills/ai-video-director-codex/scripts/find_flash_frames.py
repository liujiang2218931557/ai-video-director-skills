# -*- coding: utf-8 -*-
"""找剪辑里切镜头残留的“跳帧”：一个只有 1–2 帧的小镜头（剪映镜头分割没分干净，留了上一个镜头的一两帧），
以及单帧全黑。逐帧缩成 64×36 灰度图，相邻帧差值突然很大就算一个切点；两个切点之间只隔 1–2 帧，就是跳帧。
用法：python find_flash_frames.py 视频.mp4 [输出总览图.png]
输出：每处跳帧的帧号和时间，以及前后各 2 帧的总览图，方便肉眼确认。"""
import json
import subprocess
import sys

import numpy as np
from PIL import Image

from _ff import FF, FP
SW, SH = 64, 36


def frames(path):
    p = subprocess.Popen([FF, "-v", "error", "-i", path, "-vf", f"scale={SW}:{SH},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    raw = p.stdout.read()
    return np.frombuffer(raw, np.uint8).reshape(-1, SH, SW).astype(np.float32)


def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    s = json.loads(subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "json", path],
                                  capture_output=True, text=True).stdout)["streams"][0]["r_frame_rate"].split("/")
    fps = float(s[0]) / float(s[1])
    f = frames(path)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))          # d[i] = 第 i 帧和第 i+1 帧的差
    med = np.array([np.median(d[max(0, i - 12):i + 12]) for i in range(len(d))])
    cut = (d > 18) & (d > 3.5 * med + 4)
    cuts = np.nonzero(cut)[0] + 1                             # 新镜头从这一帧开始
    mean = f.mean(axis=(1, 2))
    bad = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a <= 2:
            bad.append(list(range(a, b)))
    for i in np.nonzero(mean < 8)[0]:
        if 0 < i < len(f) - 1 and mean[i - 1] > 25 and mean[i + 1] > 25:
            bad.append([int(i)])
    seen, groups = set(), []
    for g in sorted(bad):
        if tuple(g) not in seen:
            seen.add(tuple(g))
            groups.append(g)
    print(f"共 {len(f)} 帧，切点 {len(cuts)} 个，疑似跳帧 {len(groups)} 处：")
    for g in groups:
        print(f"  帧 {g}  时间 {g[0] / fps:.3f}s")
    print("FRAMES=" + json.dumps(sorted({i for g in groups for i in g})))
    if out and groups:
        rows = []
        for g in groups:
            idx = list(range(g[0] - 2, g[-1] + 3))
            sel = "+".join(f"eq(n\\,{i})" for i in idx)
            raw = subprocess.run([FF, "-v", "error", "-i", path, "-vf", f"select='{sel}',scale=256:144", "-vsync", "0",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            im = np.frombuffer(raw, np.uint8).reshape(-1, 144, 256, 3)
            row = np.concatenate(list(im) + [np.zeros((144, 256, 3), np.uint8)] * (7 - len(im)), axis=1)
            rows.append(row)
        Image.fromarray(np.concatenate(rows, axis=0)).save(out)
        print("总览图", out)


if __name__ == "__main__":
    main()
