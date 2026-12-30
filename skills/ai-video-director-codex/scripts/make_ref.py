# 做换人用的参考视频：短镜头放慢到 min_short 秒以上，其他长镜头按段统一加速，
# 在镜头切点上分成 n_seg 段（每段 seg_len 秒），去掉音轨，同时写时间对照表（抽完按它调回原速）
# 用法：python make_ref.py 配置.json   （配置格式见 流程\参考视频换人.md）
import json, os, subprocess, sys
from _ff import FF
cfg = json.load(open(sys.argv[1], encoding="utf-8-sig"))
SRC, END, OUT = cfg["src"], cfg["end"], cfg["out_dir"]
MIN, SEG_LEN, NSEG = cfg.get("min_short", 0.85), cfg["seg_len"], cfg.get("n_seg", 2)
SHORT = [tuple(x) for x in cfg["short"]]
KEEP = [tuple(x) for x in cfg.get("keep_speed", [])]     # 不加速的镜头
CUTS = cfg.get("cuts", [])
os.makedirs(OUT, exist_ok=True)

fixed = sorted(SHORT + KEEP)
pieces, t = [], 0.0
def add_long(a, b):
    edges = [a] + [c for c in CUTS if a < c < b] + [b]
    for x, y in zip(edges, edges[1:]): pieces.append((x, y, False))
for a, b in fixed:
    if a > t: add_long(t, a)
    pieces.append((a, b, True)); t = b
if t < END: add_long(t, END)
raw = [(a, b, s, max(b - a, MIN) if s else b - a) for a, b, s in pieces]

cum, acc = [], 0.0
for r in raw: acc += r[3]; cum.append(acc)
splits = [min(range(len(cum) - 1), key=lambda i: abs(cum[i] - acc * k / NSEG)) for k in range(1, NSEG)]
parts, s0 = [], 0
for c in splits + [len(raw) - 1]: parts.append(raw[s0:c + 1]); s0 = c + 1

lines = []
for n, part in enumerate(parts, 1):
    sl = sum(r[3] for r in part if r[2]); ll = sum(r[3] for r in part if not r[2])
    k = max(1.0, ll / (SEG_LEN - sl))
    items = [(a, b, nd if s else nd / k, s) for a, b, s, nd in part]
    fc, labels = [], []
    for j, (a, b, nd, _) in enumerate(items):
        fc.append(f"[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{(b - a) / nd:.5f},fps=30[s{j}]"); labels.append(f"[s{j}]")
    fc.append("".join(labels) + f"concat=n={len(items)}:v=1:a=0[v]")
    subprocess.run([FF, "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(fc), "-map", "[v]", "-an",
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(OUT, f"第{n}段_参考.mp4")], check=True)
    lines.append(f"== 第{n}段：{sum(x[2] for x in items):.2f} 秒，长镜头加速 {k:.3f} 倍 ==")
    pos = 0.0
    for a, b, nd, s in items:
        tag = "短镜头放慢" if s and (b - a) < nd - 1e-6 else ""
        lines.append(f"段内 {pos:6.2f}–{pos + nd:6.2f}  ←  原片 {a:6.2f}–{b:6.2f}  {tag}"); pos += nd
    lines.append("")
open(os.path.join(OUT, "时间对照.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(l for l in lines if l.startswith("==")))
