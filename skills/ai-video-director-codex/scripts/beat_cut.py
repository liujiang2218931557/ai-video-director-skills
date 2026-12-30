# 按配置把粗剪重新排到 BGM 的小节线上：每段变速并卡死整数帧，进场重拍加快推，露脸拍点加推进+滑动，可选断音
# 用法：python beat_cut.py 配置.json   （配置格式见 references/4_剪辑/剪辑.md）
import json, os, subprocess, sys, tempfile
from _ff import FF
cfg = json.load(open(sys.argv[1], encoding="utf-8-sig"))
FPS = cfg.get("fps", 24); FR = 1 / FPS
W, H = (int(v) for v in cfg.get("size", "720x1280").split("x"))
END = cfg["end"]
FACE_ZOOM = cfg.get("face_zoom", 0.24)   # 实测满意：推进 24%
SWAY = cfg.get("face_sway", 0.03)        # 滑动画面宽度的 3%
SS = 3                                   # 先放大 3 倍再推拉，防止一格一格地颤
fc, labels = [], []
for i, (a, b, ta, tb) in enumerate(cfg["pieces"]):
    b2 = b - FR                                   # 往里收一帧，防止切点残留上一个镜头
    k = (b2 - a) / (tb - ta)
    n = round(tb * FPS) - round(ta * FPS)         # 卡死整数帧，切点不漂
    fc.append(f"[0:v]trim=start={a}:end={b2},setpts=(PTS-STARTPTS)/{k:.5f},fps={FPS},"
              f"tpad=stop_mode=clone:stop=3,trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
    labels.append(f"[v{i}]")
fc.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[cat]")
T = f"(on/{FPS})"
def env(P, rise, fall):
    # 缓出推上去（三次方），再用余弦曲线缓缓落回
    u, w = f"(({T}-{P:.3f})/{rise})", f"(({T}-{P + rise:.3f})/{fall})"
    return (f"if(between({T},{P:.3f},{P + rise:.3f}),1-pow(1-{u},3),"
            f"if(between({T},{P + rise:.3f},{P + rise + fall:.3f}),0.5*(1+cos(PI*{w})),0))")
punch, face = cfg.get("punch", []), cfg.get("face", [])
zterms = [f"{A}*{env(P, 0.10, 0.6)}" for P, A in punch] + [f"{FACE_ZOOM}*{env(P, 0.35, 1.2)}" for P in face]
z = "1" + "".join("+" + t for t in zterms)
sway = "+".join(f"if(between({T},{P:.3f},{P + 1.0:.3f}),sin(PI*({T}-{P:.3f})),0)" for P in face) or "0"
x = f"max(0,min(iw-iw/zoom,iw/2-(iw/zoom/2)+{SWAY}*iw*({sway})))"
y = f"max(0,min(ih-ih/zoom,ih/2-(ih/zoom/2)-{SWAY / 2}*ih*({sway})))"
fc.append(f"[cat]scale={W * SS}:{H * SS}:flags=lanczos,zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}[v]")
if cfg.get("mute"):
    M, R = cfg["mute"]
    g = f"if(lt(t,{M}),1,if(lt(t,{M + 0.02}),1-(t-{M})/0.02,if(lt(t,{R}),0,if(lt(t,{R + 0.02}),(t-{R})/0.02,1))))"
    fc.append(f"[1:a]atrim=0:{END},volume='{g}':eval=frame[a]")
else:
    fc.append(f"[1:a]atrim=0:{END}[a]")
script = os.path.join(tempfile.gettempdir(), "beat_cut_fc.txt")
open(script, "w", encoding="utf-8").write(";\n".join(fc))
subprocess.run([FF, "-v", "error", "-y", "-i", cfg["src"], "-i", cfg["bgm"], "-filter_complex_script", script,
                "-map", "[v]", "-map", "[a]", "-t", f"{END}", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", cfg["out"]], check=True)
print("输出：", cfg["out"])
for a, b, ta, tb in cfg["pieces"]: print(f"  成片 {ta:6.2f}-{tb:6.2f} ← 粗剪 {a:6.2f}-{b:6.2f}  {(b - a) / (tb - ta):.2f}x")
