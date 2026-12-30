# 看 BGM 的节奏型：精修 BPM 和第一拍，按小节打印低频（嘟）和中高频（噔）的起音（16 分音符一格）
# 用法：python phrase.py bgm.mp3
import subprocess, sys
import numpy as np
from _ff import FF
SR, HOP, N = 22050, 128, 2048
raw = subprocess.run([FF, "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
fr = np.lib.stride_tricks.sliding_window_view(x, N)[::HOP] * np.hanning(N)
mag = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(N, 1 / SR)
fps = SR / HOP
def flux(lo, hi):
    m = np.log1p(10 * mag[:, (f >= lo) & (f < hi)])
    d = np.concatenate([[0], np.maximum(0, np.diff(m, axis=0)).sum(1)]); return d / (d.max() + 1e-9)
low, mid, full = flux(30, 180), flux(180, 5000), flux(30, 11000)
dur = len(x) / SR
lo_b, hi_b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (70, 180)
best = (-1, 0, 0)
for bpm in np.arange(lo_b, hi_b, 0.05):
    per = 60 / bpm
    for ph in np.arange(0, per, 0.005):
        idx = (np.arange(ph, dur, per) * fps).astype(int); idx = idx[idx < len(full)]
        sc = full[idx].mean()
        if sc > best[0]: best = (sc, bpm, ph)
_, bpm, ph = best
per = 60 / bpm; bar = 4 * per; six = per / 4
print(f"BPM={bpm:.2f}  一拍={per:.4f}s  第一拍={ph:.3f}s  一小节={bar:.4f}s  小节线 = {ph:.3f} + {bar:.4f}×k")
print("（BPM 判成一半或两倍时，加参数限定范围：python phrase.py bgm.mp3 110 140）")
def at(env, t):
    i = int(t * fps); return env[max(0, i - 2):i + 3].max() if 0 <= i < len(env) else 0
sym = lambda v: "█" if v > .6 else "▓" if v > .4 else "▒" if v > .25 else "·" if v > .12 else " "
t0, k = ph, 0
while t0 - bar > 0: t0 -= bar
print("小节  起点     低频(嘟)                 中高频(噔)")
while t0 < dur:
    lo = "".join(sym(at(low, t0 + i * six)) for i in range(16)); mi = "".join(sym(at(mid, t0 + i * six)) for i in range(16))
    print(f"{k:3d} {t0:7.3f}s |{lo[:4]}|{lo[4:8]}|{lo[8:12]}|{lo[12:]}|  |{mi[:4]}|{mi[4:8]}|{mi[8:12]}|{mi[12:]}|")
    k += 1; t0 += bar
