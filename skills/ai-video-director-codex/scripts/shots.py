# 列出视频的镜头切点和每个镜头的时长
# 用法：python shots.py 视频.mp4 [阈值，默认 0.25；3D/火光多的片子用 0.12 再人工合并]
import re, subprocess, sys
from _ff import FF, duration
src = sys.argv[1]
th = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
r = subprocess.run([FF, "-hide_banner", "-i", src, "-vf", f"select='gt(scene,{th})',metadata=print", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="ignore")
t, s, cur = [], [], None
for line in r.stderr.splitlines():
    m = re.search(r"pts_time:([\d.]+)", line)
    if m: cur = float(m.group(1))
    m = re.search(r"scene_score=([\d.]+)", line)
    if m and cur is not None: t.append(cur); s.append(float(m.group(1)))
cuts = [0.0] + t + [duration(src)]
print(len(t), "个切点")
for i in range(len(cuts) - 1):
    d = cuts[i + 1] - cuts[i]
    print(f"{i + 1:2d}  {cuts[i]:6.2f} -> {cuts[i + 1]:6.2f}  时长 {d:5.2f}  切换强度 {s[i - 1] if i else 0:.2f}" + ("  <短于0.5秒" if d < 0.5 else ""))
