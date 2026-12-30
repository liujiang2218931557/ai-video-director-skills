# -*- coding: utf-8 -*-
"""发布版一条命令出（11/21，从汤米第1、2集各写了一遍的 make_第N集发布版.py 收成通用的）：
  画面（原片重建的无损件）→ 补画面（从原片现裁的数码推近，盖住重建剪辑表里的黑场段）
  → 图层（HUD、贴纸：定时出现、闪、淡入淡出）→ 要放大的版本放到 1.5 倍（720p→1080p）
  → 旋转水印、即梦标（水印碰到字幕和图层自己淡出让路）→ 烧中英字幕 → 只压这一次；声音原样拷粗剪
用法（用 Python 3 的 python，别加 -I）：
  python make_release.py 配置.json                  出配置"版本"里的每一版
  python make_release.py 配置.json 抖音 B站          只出点名的版本
  python make_release.py 配置.json 抖音 --到秒 25    只压前 25 秒试看（文件名加 _试看25秒）
  python make_release.py 配置.json --只字幕          只从字幕表生成 ASS 和 SRT
  --输出目录 output   临时换输出目录（测试用）；--覆盖输出   输出已存在时默认不写，确定要覆盖才加
配置例子 make_release_配置例子.json；各项意思见 references/脚本用法.md。输入（画面、粗剪、原片、图）只读。"""
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from _ff import FF, FP  # noqa: E402

import os
DEF_WM = os.environ.get("DIRECTOR_WM_DIR", str(Path(__file__).parent))
DEF_JM = os.environ.get("DIRECTOR_LOGO", "logo.png")
FONTS_DIR = os.environ.get("DIRECTOR_FONTS", str(Path(__file__).parent / "fonts"))
FONTS_ARG = "fontsdir='" + FONTS_DIR.replace("\\", "/").replace(":", "\\:") + "'"
ANCHOR = {  # 锚点 → ffmpeg overlay 的 x、y 表达式（mx、my 是边距，720p 画面上的像素）
    "左上": ("{mx}", "{my}"), "上中": ("(W-w)/2+{mx}", "{my}"), "右上": ("W-w-{mx}", "{my}"),
    "左下": ("{mx}", "H-h-{my}"), "下中": ("(W-w)/2+{mx}", "H-h-{my}"), "右下": ("W-w-{mx}", "H-h-{my}"),
    "居中": ("(W-w)/2+{mx}", "(H-h)/2+{my}"),
}
BAD_NAME = set("\\':,;[]")


def args():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cfg_path, rest, opt = Path(a[0]).resolve(), [], {}
    i = 1
    while i < len(a):
        if a[i] in ("--到秒", "--输出目录"):
            opt[a[i]] = a[i + 1]
            i += 2
        elif a[i].startswith("--"):
            opt[a[i]] = True
            i += 1
        else:
            rest.append(a[i])
            i += 1
    return cfg_path, rest, opt


def probe(path):
    out = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"], Fraction(s["r_frame_rate"]), int(s["nb_read_packets"])


def load_subs(tsv):
    rows = []
    for line in open(tsv, encoding="utf-8-sig"):
        line = line.rstrip("\r\n")
        if not line.strip() or line.startswith("#"):
            continue
        a, b, zh, en = (line.split("\t") + ["", ""])[:4]
        rows.append((float(a), float(b), zh, en))
    return rows


def ts_ass(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ts_srt(t):
    ms = int(round(max(0.0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_subs(subs, W, H, sty, ass, srt):
    """样式照日语圣经那条：中文粗体大字在上、英文细体小字在下（\\N 换行）"""
    zh, en, mv = sty["中文字号"], sty["英文字号"], sty["下边距"]
    head = ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
            "MarginV, Encoding\n"
            f"Style: Default,{sty['字体']},{zh},&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,"
            f"{mv},1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = [f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},Default,,0,0,0,,{z}" + (f"\\N{{\\fs{en}\\b0}}{e}" if e else "")
          for a, b, z, e in subs]
    ass.write_text(head + "\n".join(ev) + "\n", encoding="utf-8-sig")
    srt.write_text("\n".join(f"{i}\n{ts_srt(a)} --> {ts_srt(b)}\n{z}" + (f"\n{e}" if e else "") + "\n"
                             for i, (a, b, z, e) in enumerate(subs, 1)), encoding="utf-8-sig")


def num(x):
    return f"{x:g}"


def main():
    cfg_path, wanted, opt = args()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base = cfg_path.parent

    def R(p):
        q = Path(p)
        return (q if q.is_absolute() else base / q).resolve()

    video, audio = R(cfg["画面"]), R(cfg["声音"])
    W, H, fps, NF = probe(video)
    fps_s = f"{fps.numerator}/{fps.denominator}"
    name = cfg.get("名字", video.stem)
    if BAD_NAME & set(name):
        sys.exit(f"名字里别带这些字符（ffmpeg 滤镜会读错）：{''.join(sorted(BAD_NAME))}")
    # 字体默认思源黑体，文件在 FONTS_DIR
    sty = {"字体": "Source Han Sans SC", "中文字号": 56, "英文字号": 34, "下边距": 26, **cfg.get("字幕样式", {})}
    subs, ass = [], None
    if cfg.get("字幕表"):
        tsv = R(cfg["字幕表"])
        subs = load_subs(tsv)
        ass, srt = tsv.parent / f"{name}_中英.ass", tsv.parent / f"{name}_中英.srt"
        for output in (ass, srt):
            if output.resolve() in {video, audio, tsv, cfg_path} or output.is_symlink():
                sys.exit(f"字幕输出与输入或链接冲突：{output}")
            if output.exists() and not opt.get("--覆盖输出"):
                sys.exit(f"保留旧字幕 {output}，请换版本名或在确认后显式覆盖输出。")
        write_subs(subs, W, H, sty, ass, srt)
        print(f"字幕 {len(subs)} 条 → {ass}、{srt.name}")
    if opt.get("--只字幕"):
        return

    vers = cfg["版本"]
    names = wanted or list(vers)
    for n in names:
        if n not in vers:
            sys.exit(f"配置里没有版本「{n}」，有的是：{'、'.join(vers)}")
    outdir = Path(opt["--输出目录"]).resolve() if opt.get("--输出目录") else R(cfg["输出目录"])
    secs = float(opt["--到秒"]) if opt.get("--到秒") else None
    fixes, layers = cfg.get("补画面", []), cfg.get("图层", [])

    # 原件不动：输出撞上任何输入就拒绝；输出已存在不写
    inputs = {video, audio, *(R(p["原片"]) for p in fixes), *(R(L.get("图") or L["视频"]) for L in layers)}
    if cfg.get("字幕表"):
        inputs.add(R(cfg["字幕表"]))
    outs = {}
    for n in names:
        stem = vers[n]["文件名"] + (f"_试看{num(secs)}秒" if secs else "")
        o = (outdir / f"{stem}.mp4").resolve()
        if o in inputs:
            sys.exit(f"拒绝：输出 {o} 就是输入文件之一（导演的原件不动）")
        if o.exists() and not opt.get("--覆盖输出"):
            sys.exit(f"输出 {o} 已经存在：旧成片换个文件名（加 _v2），确定要覆盖再加 --覆盖输出")
        outs[n] = o
    outdir.mkdir(parents=True, exist_ok=True)

    # ---------- 画面这条链（各版本共用到放大之前） ----------
    ins, fg, cur = [["-i", str(video)]], [], "[0:v]"
    for k, p in enumerate(fixes):
        idx = len(ins)
        ins.append(["-i", str(R(p["原片"]))])
        s0, s1, at = p["原片起帧"], p["原片止帧"], p["放在帧"]
        w, h, x, y = p["裁"]
        chain = (f"[{idx}:v]trim=start_frame={s0}:end_frame={s1 + 1},setpts=PTS-STARTPTS+{num(at / float(fps))}/TB,"
                 f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos" + (",unsharp=5:5:0.6" if p.get("锐化", True) else ""))
        fg.append(chain + f"[fix{k}]")
        a, b = (at - 0.5) / float(fps), (at + (s1 - s0 + 1) - 0.5) / float(fps)
        fg.append(f"{cur}[fix{k}]overlay=eof_action=pass:enable='between(t,{a:.4f},{b:.4f})'[vf{k}]")
        cur = f"[vf{k}]"
    boxes720 = []  # (从秒, 到秒, x0, y0, x1, y1)：画面坐标，给水印让路
    for k, L in enumerate(layers):
        idx = len(ins)
        if L.get("视频"):   # 带透明通道的小动画（qtrle/png 的 mov），从「从秒」开始播一遍，播完就没了
            ins.append(["-itsoffset", num(L["从秒"]), "-i", str(R(L["视频"]))])
            iw, ih, _, _ = probe(R(L["视频"]))
        else:
            ins.append(["-loop", "1", "-framerate", fps_s, "-t", num(L["到秒"] + 1), "-i", str(R(L["图"]))])
            iw, ih = Image.open(R(L["图"])).size
        chain = f"[{idx}:v]"
        if L.get("宽"):
            chain += f"scale={L['宽']}:-1:flags=lanczos,"
            iw, ih = L["宽"], round(ih * L["宽"] / iw)
        chain += "format=rgba"
        if L.get("淡入"):
            chain += f",fade=t=in:st={num(L['淡入'][0])}:d={num(L['淡入'][1])}:alpha=1"
        if L.get("淡出"):
            chain += f",fade=t=out:st={num(L['淡出'][0])}:d={num(L['淡出'][1])}:alpha=1"
        fg.append(chain + f"[L{k}]")
        mx, my = L.get("边距", [0, 0])
        if "x" in L:
            xe, ye = str(L["x"]), str(L["y"])
        else:
            xe, ye = (s.format(mx=mx, my=my) for s in ANCHOR[L.get("锚", "左上")])
        # 闪：[起, 止, 周期]，前半周期亮、后半周期灭；区间左闭右开
        off = "+".join(f"gte(t,{num(s)})*lt(t,{num(e)})*gte(mod(t-{num(s)},{num(P)}),{num(P / 2)})"
                       for s, e, P in L.get("闪", []))
        en = f"between(t,{num(L['从秒'])},{num(L['到秒'])})" + (f"*(1-({off}))" if off else "")
        eof = ":eof_action=pass" if L.get("视频") else ""
        fg.append(f"{cur}[L{k}]overlay={xe}:{ye}{eof}:enable='{en}'[vl{k}]")
        cur = f"[vl{k}]"
        px = eval(xe.replace("W", str(W)).replace("w", str(iw)).replace("H", str(H)).replace("h", str(ih)))  # noqa: S307
        py = eval(ye.replace("W", str(W)).replace("w", str(iw)).replace("H", str(H)).replace("h", str(ih)))  # noqa: S307
        boxes720.append((L["从秒"], L["到秒"], px, py, px + iw, py + ih))
    a_idx = len(ins)
    ins.append(["-i", str(audio)])

    for n in names:
        v = vers[n]
        up = v.get("放大", False)
        S = (1.5 if up is True else float(up)) if up else 1.0
        OW, OH = round(W * S), round(H * S)
        wm, jm, lt = v.get("水印"), v.get("即梦标"), bool(v.get("LibTV标"))   # LibTV标：右上角前 3.5 秒（wm_orbit 画）
        pipe = bool(wm or jm or lt)
        g, c = list(fg), cur
        if up:
            g.append(f"{c}scale={OW}:{OH}:flags=lanczos,setsar=1[up]")
            c = "[up]"
        cmd = [FF, "-v", "error", "-y"] + [x for i in ins for x in i]
        if pipe:
            cmd += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{OW}x{OH}", "-r", fps_s, "-i", "pipe:0"]
            g.append(f"{c}[{len(ins)}:v]overlay=0:0:format=auto[wm]")
            c = "[wm]"
        g.append(f"{c}ass={ass.name}:{FONTS_ARG},format=yuv420p[vo]" if ass else f"{c}format=yuv420p[vo]")
        cmd += ["-filter_complex", ";".join(g), "-map", "[vo]", "-map", f"{a_idx}:a",
                "-c:v", "libx264", "-crf", str(v.get("crf", 12)), "-preset", "slow", "-c:a", "copy"]
        # 不限时长的话，图层的循环输入（到秒+1）会把画面拖长、最后一帧定格（11/25 第4集多出 1 秒），按画面帧数截齐
        cmd += ["-t", num(secs) if secs else f"{NF / float(fps):.4f}"]
        cmd += ["-movflags", "+faststart", str(outs[n])]
        cwd = str(ass.parent) if ass else None   # ass 滤镜在 Windows 上用相对文件名最省事
        print(f"出「{n}」：{OW}x{OH} crf {v.get('crf', 12)}" + (f"，水印「{wm}」" if wm else "") + ("，即梦标" if jm else ""))
        if not pipe:
            subprocess.run(cmd, check=True, cwd=cwd)
            print("  成片", outs[n])
            continue

        # ---------- 水印层：逐帧画好从管道喂给 ffmpeg ----------
        if OW < OH and wm:
            sys.exit("竖屏的旋转水印还没做（wm_orbit 按横屏 16:9 写的）")
        sys.path.insert(0, DEF_WM)
        import wm_orbit as WO
        if not hasattr(WO, "_one_box"):
            WO._one_box = WO._dist_to_box
            WO._dist_to_box = lambda cx, cy, bl: min(WO._one_box(cx, cy, b) for b in bl)   # 让路框可以有好几个
        WO.configure(OW / 1280, wm or "", libtv=lt)
        jcfg = {"图": DEF_JM, "位置": [30, 26], "秒": 3.5, "淡出": 0.25, **(jm if isinstance(jm, dict) else {})}
        JMI = Image.open(jcfg["图"]).convert("RGBA") if jm else None
        if JMI is not None and OW != 1920:   # 即梦标的大小和位置按 1080p 定的
            k = OW / 1920
            JMI = JMI.resize((round(JMI.width * k), round(JMI.height * k)), Image.LANCZOS)
        jx, jy = (round(c * OW / 1920) for c in jcfg["位置"])
        zh, enz, mv = sty["中文字号"], sty["英文字号"], sty["下边距"]

        def boxes(t):
            bl = []
            for a, b, z, e in subs:
                if a <= t < b:
                    w = min(OW - 40, len(z) * zh * S + 40)
                    top = OH - mv * S - (zh + (enz if e else 0)) * S * 1.25 - 20
                    bl.append((OW / 2 - w / 2, top, OW / 2 + w / 2, OH))
            for a, b, x0, y0, x1, y1 in boxes720:
                if a <= t < b:
                    bl.append((x0 * S - 20, y0 * S - 20, x1 * S + 20, y1 * S + 20))
            return bl or None

        frames = min(NF, round(secs * float(fps))) if secs else NF
        blank = bytes(OW * OH * 4)
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=cwd)
        try:
            for k in range(frames):
                t = k / float(fps)
                ovs = list(WO.overlays(k, float(fps), avoid=boxes(t))) if (wm or lt) else []
                hold, fade = jcfg["秒"], jcfg["淡出"]
                if JMI is not None and t < hold + fade:
                    im = JMI
                    if t > hold:
                        al = 1 - (t - hold) / fade
                        im = JMI.copy()
                        im.putalpha(JMI.getchannel("A").point(lambda q: int(q * al)))
                    ovs = [(im, jx, jy)] + ovs
                if not ovs:
                    p.stdin.write(blank)
                    continue
                fr = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
                for im, x, y in ovs:
                    fr.alpha_composite(im, (x, y))
                p.stdin.write(fr.tobytes())
        except BrokenPipeError:
            pass
        try:
            p.stdin.close()
        except BrokenPipeError:
            pass
        if p.wait() != 0:
            sys.exit(f"ffmpeg 出错（{n}）")
        print("  成片", outs[n])


if __name__ == "__main__":
    main()
