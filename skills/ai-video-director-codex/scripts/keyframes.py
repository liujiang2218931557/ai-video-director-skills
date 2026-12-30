# 每个镜头取中间一帧：原图存进输出目录，带编号的小图拼成一张总览
# 用法：python keyframes.py 视频.mp4 输出目录 临时目录 [切点阈值，默认 0.25]
import os, re, subprocess, sys
from _ff import FF
src, out, tmp = sys.argv[1], sys.argv[2], sys.argv[3]
th = sys.argv[4] if len(sys.argv) > 4 else "0.25"
os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)
txt = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots.py"), src, th],
                     capture_output=True, text=True, encoding="utf-8").stdout
shots = [(int(a), float(b), float(c)) for a, b, c in re.findall(r"^\s*(\d+)\s+([\d.]+) ->\s+([\d.]+)", txt, re.M)]
font = "C\\:/Windows/Fonts/arial.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
for n, a, b in shots:
    t = (a + b) / 2
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
                    os.path.join(out, f"镜头{n:02d}_{a:.2f}s.png")], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf",
                    f"scale=300:-2,drawtext=fontfile='{font}':text='{n:02d} {a:.2f}-{b:.2f}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black",
                    os.path.join(tmp, f"t{n:03d}.png")], check=True)
cols = 6
subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(tmp, "t%03d.png"), "-vf",
                f"tile={cols}x{(len(shots) + cols - 1) // cols}:padding=2", "-frames:v", "1", os.path.join(tmp, "总览.jpg")], check=True)
print(len(shots), "个镜头；总览图：", os.path.join(tmp, "总览.jpg"))
