# -*- coding: utf-8 -*-
"""原片重建（11/12，从尸兄第3、4集的一次性脚本收成通用的）：
六酱在剪映拼好的粗剪画质会掉（剪映重编码、HEVC、有时只能分割跳帧），这里把粗剪的每一帧换回原片的同一帧：
  1. 粗剪逐帧去原片里找最像的那帧（只比上面 3/4，避开烧进去的字幕；可试镜像）→ 剪辑表.csv
  2. 列出 1–2 帧的闪帧候选（只列不换：故意插的快切也会被列进来，六酱 11/12 定看图确认后把帧号填进配置"闪帧"才用前一帧顶掉）、
     剪映靠重复帧放慢的段（换成 minterpolate 运动补帧，起止帧和时长不变）
  3. 可选：某段换成另一条补拍（换片段，连声音一起换）、某几帧换成加过特效的图（换帧）
  4. 无损拼好 → 成片（crf 12；声音默认原样拷粗剪的音轨，BGM、音量都是六酱混好的）
用法（用 Python 3 的 python，别加 -I）：
  python rebuild_from_cut.py 配置.json            # 全跑
  python rebuild_from_cut.py 配置.json --只看      # 只匹配和检测，打印闪帧、放慢段、剪辑表，不出片（先看一眼再出）
  python rebuild_from_cut.py 配置.json --重新匹配  # 粗剪没变时默认用上次的匹配结果，加这个强制重比
  python rebuild_from_cut.py 配置.json --覆盖输出  # 输出文件已存在时默认不写（旧成片换版本名），确定要覆盖旧成片才加
输入的粗剪、原片、补拍只读：输出、剪辑表、中间文件撞上任何一个输入都直接拒绝。
配置写法见同目录 rebuild_配置例子.json；每一项的意思见 references/脚本用法.md。"""
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from _ff import FF  # noqa: E402
from _edl import (check_outputs, find_flash, find_slow, load_cfg, make_plan, match_cached, probe,  # noqa: E402
                  segments)


def P(base, x):
    """相对路径按 base 算（原片、补拍按原片目录）"""
    p = Path(x)
    return (p if p.is_absolute() else Path(base) / p).resolve()


def main():
    only_look = "--只看" in sys.argv
    rematch = "--重新匹配" in sys.argv
    overwrite = "--覆盖输出" in sys.argv
    C = load_cfg(sys.argv[1])
    cfg, cut, rawdir, raws, logdir, R = C["cfg"], C["cut"], C["rawdir"], C["raws"], C["logdir"], C["R"]
    tmp = R(cfg["临时目录"]) if cfg.get("临时目录") else logdir / "_临时"
    out = R(cfg["输出"])
    stem = cfg.get("名字", cut.stem)

    # ---------- 0. 原件不动：要写的文件不能是任何输入 ----------
    swaps = cfg.get("换片段", [])
    inputs = [cut, *raws, *(P(rawdir, s["原片"]) for s in swaps)]
    for r in cfg.get("换帧", []):
        d = R(r["图目录"])
        inputs += [P(rawdir, r["原片"]), *(d / r.get("文件名", "{:04d}.png").format(j) for j in range(r["起帧"], r["止帧"] + 1))]
    writes = [out, logdir / f"{stem}_剪辑表.csv", logdir / f"_{stem}_匹配缓存.npz", tmp / f"{stem}_重建_无损.mkv",
              tmp / f"{stem}_音轨.wav", R(cfg["对白wav"]) if cfg.get("对白wav") else None]
    bad = check_outputs(inputs, writes)
    if bad:
        sys.exit("拒绝运行（导演的原件不动）：\n  " + "\n  ".join(bad))
    if out.exists() and not overwrite:
        msg = f"输出 {out} 已经存在：旧成片别覆盖，配置里的“输出”换个版本名（比如加 _v2）；确定要覆盖再加 --覆盖输出"
        if not only_look:
            sys.exit(msg)
        print("⚠ " + msg)
    tmp.mkdir(parents=True, exist_ok=True)

    # ---------- 1. 匹配（粗剪和原片都没变就用缓存） ----------
    cands, best, rawcuts = match_cached(cut, raws, logdir / f"_{stem}_匹配缓存.npz",
                                        cfg.get("比上面几成", 0.75), cfg.get("试镜像", True), rematch)
    W, H, FPS = probe(cut)
    W, H, _ = probe(raws[0])
    if "尺寸" in cfg:
        W, H = cfg["尺寸"]
    N = len(best)
    plan = make_plan(cands, best)
    low = [f for f in range(N) if plan[f] is not None and best[f, 2] < 0.85]

    # ---------- 2. 闪帧、放慢段 ----------
    # 闪帧只出候选、不自动换（故意插的 1–2 帧快切也会被列进来，六酱 11/12 定）：看 cut_check 的图确认后，
    # 把要换的帧号写进配置 "闪帧": [546, 547]，才用前一帧顶掉。旧配置写的 "自动" 也按"只列候选"处理。
    fl_cfg = cfg.get("闪帧", "候选")
    flash_cands = find_flash(plan, rawcuts)
    flash = [] if isinstance(fl_cfg, str) else [int(f) for f in fl_cfg]
    slow_cfg = cfg.get("放慢补帧", "自动")
    if slow_cfg == "自动":
        slow = [(a, b) for a, b, _, _ in find_slow(plan, rawcuts)]
    else:
        slow = [tuple(x) for x in slow_cfg]
    for f in flash:
        plan[f] = plan[f - 1]

    # 换片段：某段换成另一条（比如重抽的补拍），按"那条第 起秒 秒起、倍速"取帧
    for s in swaps:
        sp = P(rawdir, s["原片"])
        _, _, sfps = probe(sp)
        for f in range(s["起帧"], s["止帧"]):
            t = s.get("起秒", 0) + (f - s["起帧"]) / FPS * s.get("倍速", 1)
            plan[f] = (str(sp), int(round(t * sfps)), False)
    swapped = {f for s in swaps for f in range(s["起帧"], s["止帧"])}
    slow = [(a, b) for a, b in slow if not any(a <= f <= b for f in swapped)]

    # 剪辑表、段表
    name = lambda p: Path(p).relative_to(rawdir).as_posix() if Path(p).is_relative_to(rawdir) else str(p)
    with open(logdir / f"{stem}_剪辑表.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["粗剪起始帧", "粗剪结束帧(不含)", "起始秒", "时长秒", "原片", "镜像", "原片起始帧", "原片结束帧", "备注"])
        for a, b in segments(plan, rawcuts):
            p = plan[a]
            note = "补帧" if any(x <= a <= y for x, y in slow) else ("换片段" if a in swapped else "")
            if p is None:
                w.writerow([a, b, f"{a / FPS:.3f}", f"{(b - a) / FPS:.2f}", "黑场", "", "", "", ""])
            else:
                w.writerow([a, b, f"{a / FPS:.3f}", f"{(b - a) / FPS:.2f}", name(p[0]), "是" if p[2] else "",
                            p[1], plan[b - 1][1], note])
    print(f"粗剪 {N} 帧 {FPS:g}fps，出 {W}x{H}")
    print(f"闪帧候选（没换，只是检出来的 1–2 帧小段，可能是残留也可能是故意的快切）：{flash_cands or '无'}")
    if flash_cands:
        print("  → 用 cut_check.py 加 --配置 出图看，确认是残留的帧号填进配置 \"闪帧\": [...] 再跑才会换；"
              "没列出来不等于没问题，还得看画面听声音")
    print(f"闪帧（这次用前一帧顶掉，配置里确认过的）：{flash or '无'}")
    print(f"放慢段（改补帧）：{[(a, b, f'{a / FPS:.2f}s') for a, b in slow] or '无'}")
    if low:
        print(f"⚠ 相似度低于 0.85 的帧 {len(low)} 个（可能是剪映加了特效、字、转场，或者原片没给全）：{low[:20]}{'…' if len(low) > 20 else ''}")
    if any(p is not None and p[2] for p in plan):
        print("⚠ 有镜像的段（剪辑表里标了），出片时会照样翻过来")
    print("剪辑表", logdir / f"{stem}_剪辑表.csv")
    if only_look:
        return

    # ---------- 3. 补帧 ----------
    FS = W * H * 3 // 2
    vf_size = f"scale={W}:{H}"
    interp = {}
    for a, b in slow:
        pth, s0, mir = plan[a]
        s1 = plan[b][1]
        n, m = b - a + 1, s1 - s0 + 1
        # 多选两帧原片垫在尾巴上：minterpolate 输出到最后一帧原片就停，不垫会少两帧
        vf = (f"select='between(n\\,{s0}\\,{s1 + 2})',setpts=N*{(n - 1) / (m - 1):.6f}/{FPS}/TB,"
              f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{vf_size}"
              + (",hflip" if mir else ""))
        raw = subprocess.run([FF, "-v", "error", "-i", pth, "-vf", vf, "-vsync", "cfr", "-r", str(FPS),
                              "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True, check=True).stdout
        frames = [raw[q * FS:(q + 1) * FS] for q in range(len(raw) // FS)]
        while len(frames) < n:
            frames.append(frames[-1])
        for q, f in enumerate(range(a, b + 1)):
            interp[f] = frames[q]
        print(f"  补帧 {a}-{b}：{name(pth)} {s0}-{s1}，原片 {m} 帧 → {n} 帧")

    # 换帧：原片某几帧换成加过特效的图（比如红眼拖影）
    over = {}
    for r in cfg.get("换帧", []):
        rp, d, fmt = str(P(rawdir, r["原片"])), R(r["图目录"]), r.get("文件名", "{:04d}.png")
        for j in range(r["起帧"], r["止帧"] + 1):
            if (d / fmt.format(j)).exists():
                over[(rp, j)] = d / fmt.format(j)

    # ---------- 4. 无损拼 ----------
    class Dec:
        def __init__(self, path, mir):
            self.path, self.mir = path, mir
            self.open()

        def open(self):
            vf = vf_size + (",hflip" if self.mir else "")
            self.p = subprocess.Popen([FF, "-v", "error", "-i", self.path, "-vf", vf, "-f", "rawvideo", "-pix_fmt",
                                       "yuv420p", "-"], stdout=subprocess.PIPE, bufsize=FS * 4)
            self.idx, self.buf = -1, None

        def get(self, j):
            if j < self.idx:          # 粗剪里同一原片的帧往回用了（比如把后面的镜头提到开头）：从头再读
                self.p.kill()
                self.open()
            while self.idx < j:
                b = self.p.stdout.read(FS)
                if len(b) < FS:
                    break
                self.buf, self.idx = b, self.idx + 1
            return self.buf

    BLACK = bytes([16]) * (W * H) + bytes([128]) * (W * H // 2)
    decs = {}
    lossless = tmp / f"{stem}_重建_无损.mkv"
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast",
                            str(lossless)], stdin=subprocess.PIPE)
    used_over = 0
    for f in range(N):
        if f in interp:
            enc.stdin.write(interp[f])
            continue
        if plan[f] is None:
            enc.stdin.write(BLACK)
            continue
        pth, j, mir = plan[f]
        key = (pth, mir)
        if key not in decs:
            decs[key] = Dec(pth, mir)
        buf = decs[key].get(j)
        if (pth, j) in over:
            buf = subprocess.run([FF, "-v", "error", "-i", str(over[(pth, j)]), "-vf", vf_size, "-f", "rawvideo",
                                  "-pix_fmt", "yuv420p", "-"], capture_output=True, check=True).stdout
            used_over += 1
        enc.stdin.write(buf)
    enc.stdin.close()
    enc.wait()
    for d in decs.values():
        d.p.kill()
    print("画面拼好", lossless, f"（换帧 {used_over} 帧）" if over else "")

    # ---------- 5. 声音 ----------
    voice = [s for s in swaps if s.get("换声音")]
    if voice:
        audio = tmp / f"{stem}_音轨.wav"
        build_audio(cut, rawdir, voice, FPS, audio)
        acodec = ["-c:a", "aac", "-b:a", "320k"]
    else:
        audio, acodec = cut, ["-c:a", "copy"]
    if cfg.get("对白wav"):
        dialog_wav(plan, R(cfg["对白wav"]), N, FPS)

    # ---------- 6. 成片（别加 -shortest：会吃掉最后一帧黑场） ----------
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", str(lossless), "-i", str(audio), "-map", "0:v", "-map", "1:a?",
                    "-c:v", "libx264", "-crf", str(cfg.get("crf", 12)), "-preset", "slow", "-pix_fmt", "yuv420p",
                    *acodec, "-movflags", "+faststart", str(out)], check=True)
    print("成片", out)


def build_audio(cut, rawdir, voice, FPS, outp, SR=44100):
    """换片段的人声：粗剪这段原来的声音换成新那条的（同样起秒、倍速，atempo 不变调），响度对齐、过限幅器、两头 15ms 交叉淡化。
    只适合这段底下没有 BGM 的情况（有 BGM 会被一起换掉），跑之前听一下粗剪那段。"""
    def dec(p, af=None):
        cmd = [FF, "-v", "error", "-i", str(p)] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
        return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

    def speech_rms(x):
        h = SR // 20
        m = x.mean(1)
        bl = np.array([np.sqrt((m[i * h:(i + 1) * h] ** 2).mean()) for i in range(len(m) // h)])
        return np.sqrt((bl[bl > bl.max() * 0.25] ** 2).mean()) if len(bl) and bl.max() > 0 else 1e-6

    out = dec(cut)
    for s in voice:
        sp = P(rawdir, s["原片"])
        dur = (s["止帧"] - s["起帧"]) / FPS
        S0, R = s.get("起秒", 0), s.get("倍速", 1)
        a0, n = int(round(s["起帧"] / FPS * SR)), int(round(dur * SR))
        old = out[a0:a0 + n].copy()
        chain = f"atrim={S0}:{S0 + dur * R + 0.1},asetpts=PTS-STARTPTS" + (f",atempo={R}" if R != 1 else "")
        g = speech_rms(old) / speech_rms(dec(sp, chain)[:n])
        new = dec(sp, chain + f",volume={g:.4f},alimiter=limit=0.95:attack=2:release=40:level=disabled")[:n]
        if len(new) < n:
            new = np.vstack([new, np.zeros((n - len(new), 2), np.float32)])
        fade = int(0.015 * SR)
        w = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
        new[:fade] = old[:fade] * (1 - w) + new[:fade] * w
        new[-fade:] = new[-fade:] * (1 - w) + old[-fade:] * w
        out[a0:a0 + n] = new
        print(f"  换声音 {s['起帧']}-{s['止帧']}：{sp.name} 第 {S0} 秒起 {R} 倍速，增益 {20 * np.log10(g):.1f} dB")
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                    str(outp)], input=out.astype(np.float32).tobytes(), check=True)


def dialog_wav(plan, outp, N, FPS, SR=16000):
    """按逐帧对应拼原片的声音（没有 BGM），只给 whisper 对字幕时间用。"""
    import wave
    aud, fps = {}, {}
    L = int(SR / FPS)
    out = np.zeros(N * L, np.float32)
    for f in range(N):
        if plan[f] is None:
            continue
        pth, j, _ = plan[f]
        if pth not in aud:
            aud[pth] = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", pth, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                                    capture_output=True).stdout, np.float32)
            fps[pth] = probe(pth)[2]
        s = int(round(j / fps[pth] * SR))
        seg = aud[pth][s:s + L]
        out[f * L:f * L + len(seg)] = seg
    with wave.open(str(outp), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    print("对白 wav", outp)


if __name__ == "__main__":
    main()
