# -*- coding: utf-8 -*-
"""像素预演引擎：纯 Python 渲染透视白模（方盒小人＋相机），不开 Blockout，30 秒整条约 25 秒。
用法见同目录 example_bag_snatch.py 和 references/3_分镜/选读_白模预演（Blockout）.md「像素预演」。
依赖 PIL、numpy（这台机器用 Python 3）。ffmpeg 走 scripts/_ff.py。

你的脚本里写：镜头函数 shotN(tl) -> (三角形列表, (相机位置, 目标点, 焦距mm))，tl＝镜头内时间（秒）；
然后 engine.main(SHOTS, CUTS, LABELS)。命令行：脚本.py 输出目录 [preview]
  整条：输出目录里出 干净版.mp4（拿去垫/看）＋标注版.mp4（镜头号、景别运镜字，只给人看）＋关键帧\\镜头NN.png（每镜中间一帧，当构图底稿）
  preview：只出每镜中间一帧，几秒钟，用来和原片并排对照调参数"""
import math, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
W, H, S = 320, 180, 4            # 低分辨率渲染，最近邻放大 S 倍：1280x720，像素感
FPS = 24
BG = (30, 34, 42)
NEAR = 0.12
LIGHT = np.array([0.35, 0.8, -0.5]); LIGHT /= np.linalg.norm(LIGHT)


def sstep(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t


def kf(keys, t):
    """Catmull-Rom 关键帧插值：keys=[(时间, 数值元组)]，两点之间自带缓入缓出。"""
    ts = [k[0] for k in keys]; vs = [np.array(k[1], float) for k in keys]
    if t <= ts[0]: return vs[0]
    if t >= ts[-1]: return vs[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    p0 = vs[i - 1] if i > 0 else vs[i]; p1 = vs[i]; p2 = vs[i + 1]; p3 = vs[i + 2] if i + 2 < len(vs) else vs[i + 1]
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def shake(t, amp):
    """手持感：小幅抖动，不是任何真实原片的抖法。"""
    return amp * np.array([math.sin(t * 7.3) + 0.5 * math.sin(t * 13.1), math.sin(t * 9.1 + 1) * 0.7, math.sin(t * 5.7 + 2) * 0.4])


# ---------- 几何：方盒 → 三角形 (顶点, 法线, 颜色) ；世界坐标：x 右、y 上、z 朝里（米）----------
def box(x0, x1, y0, y1, z0, z1, col):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 1, 2, 3, (0, 0, -1)), (4, 5, 6, 7, (0, 0, 1)), (0, 4, 7, 3, (-1, 0, 0)), (1, 5, 6, 2, (1, 0, 0)), (3, 2, 6, 7, (0, 1, 0)), (0, 1, 5, 4, (0, -1, 0))]
    out = []
    for a, b, c, d, n in faces:
        out.append(((v[a], v[b], v[c]), n, col)); out.append(((v[a], v[c], v[d]), n, col))
    return out


def fig(x, z, y0, y1, w, d, col, head=0.28):
    """小人：身体方盒（底 y0、顶 y1、宽 w、厚 d）＋头方块。站姿 y0=0，坐姿 y0≈0.48。"""
    hc = tuple(int(c * 0.55 + 110) for c in col)
    return box(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, col) + box(x - head / 2, x + head / 2, y1, y1 + head, z - head / 2, z + head / 2, hc)


def ground(x0, x1, z0, z1, tile=3.0):
    """地面：深浅两色棋盘格的大块（不画线），镜头移动时有视差可看。"""
    out = []; i = 0; x = x0
    while x < x1:
        z = z0; j = 0
        while z < z1:
            c = (62, 66, 76) if (i + j) % 2 == 0 else (54, 58, 68)
            xa, xb, za, zb = x, min(x + tile, x1), z, min(z + tile, z1)
            out += [(((xa, 0, za), (xb, 0, za), (xb, 0, zb)), (0, 1, 0), c), (((xa, 0, za), (xb, 0, zb), (xa, 0, zb)), (0, 1, 0), c)]
            z += tile; j += 1
        x += tile; i += 1
    return out


def wall_x(x, z0, z1, h=3.6, tile=3.0):
    """沿 z 的侧墙，分段上深浅两色。"""
    out = []; z = z0; j = 0
    while z < z1:
        c = (98, 102, 114) if j % 2 == 0 else (86, 90, 102)
        out += box(x - 0.1, x + 0.1, 0, h, z, min(z + tile, z1), c); z += tile; j += 1
    return out


def wall_z(z, x0, x1, h=3.6, tile=2.5):
    """背墙，沿 x 分段。"""
    out = []; x = x0; j = 0
    while x < x1:
        c = (104, 98, 92) if j % 2 == 0 else (92, 86, 82)
        out += box(x, min(x + tile, x1), 0, h, z - 0.1, z + 0.1, c); x += tile; j += 1
    return out


def alley(zmax=16, hw=2.5):
    """巷子：地面＋两侧墙（x=±hw）＋尽头墙（z=zmax）。"""
    return ground(-hw, hw, -3, zmax) + wall_x(-hw, -3, zmax) + wall_x(hw, -3, zmax) + wall_z(zmax, -hw, hw)


# ---------- 渲染：近平面裁剪 + z-buffer 光栅化 ----------
def clip_near(poly):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ia, ib = a[2] >= NEAR, b[2] >= NEAR
        if ia: out.append(a)
        if ia != ib:
            t = (NEAR - a[2]) / (b[2] - a[2]); out.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(3)))
    return out


def raster(img, zb, p, col):
    (x0, y0, i0), (x1, y1, i1), (x2, y2, i2) = p
    minx, maxx = max(int(math.floor(min(x0, x1, x2))), 0), min(int(math.ceil(max(x0, x1, x2))), W - 1)
    miny, maxy = max(int(math.floor(min(y0, y1, y2))), 0), min(int(math.ceil(max(y0, y1, y2))), H - 1)
    if minx > maxx or miny > maxy: return
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(den) < 1e-9: return
    X, Y = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
    a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
    b = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
    c = 1 - a - b
    m = (a >= 0) & (b >= 0) & (c >= 0)
    dep = a * i0 + b * i1 + c * i2
    sub = zb[miny:maxy + 1, minx:maxx + 1]; upd = m & (dep > sub)
    sub[upd] = dep[upd]; img[miny:maxy + 1, minx:maxx + 1][upd] = col


def render(tris, cam):
    """cam=(位置, 目标点, 焦距mm)；焦距按 36mm 宽画幅算：35 广、50 标准、85 压缩感强。"""
    pos, tgt, fmm = cam
    f = tgt - pos; f /= np.linalg.norm(f); r = np.cross([0, 1, 0], f); r /= np.linalg.norm(r); u = np.cross(f, r)
    foc = (W / 2) * fmm / 18.0
    img = np.empty((H, W, 3), np.uint8); img[:] = BG
    zb = np.zeros((H, W))
    for v, n, col in tris:
        va = np.array(v)
        if np.dot(n, va.mean(axis=0) - pos) >= 0: continue
        k = 0.5 + 0.5 * max(0.0, float(np.dot(n, LIGHT)))
        c = tuple(int(x * k) for x in col)
        cs = [(float((p - pos) @ r), float((p - pos) @ u), float((p - pos) @ f)) for p in va]
        poly = clip_near(cs)
        if len(poly) < 3: continue
        sp = [(W / 2 + foc * x / z, H / 2 - foc * y / z, 1.0 / z) for x, y, z in poly]
        for i in range(1, len(sp) - 1): raster(img, zb, (sp[0], sp[i], sp[i + 1]), c)
    return img


def _shot_of(t, cuts):
    for i in range(len(cuts) - 1):
        if t < cuts[i + 1] or i == len(cuts) - 2: return i
    return len(cuts) - 2


def _frame(shots, cuts, i):
    t = i / FPS; s = _shot_of(t, cuts)
    tris, cam = shots[s](t - cuts[s])
    return Image.fromarray(render(tris, cam)).resize((W * S, H * S), Image.NEAREST), s


def _labeled(im, s, t, cuts, labels):
    try: font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 28)
    except OSError: font = ImageFont.load_default()
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * S, 44], fill=(0, 0, 0))
    d.text((12, 6), f'镜头{s + 1}   {cuts[s]:.1f}–{cuts[s + 1]:.1f}s   {labels[s]}   [{t:5.2f}s]', font=font, fill=(255, 235, 90))
    return im


def main(shots, cuts, labels, argv=None):
    """shots: 镜头函数列表；cuts: 切点秒数（长度＝镜头数＋1，首 0 尾＝总时长）；labels: 每镜一句景别运镜。"""
    argv = argv or sys.argv
    out = Path(argv[1]); preview = len(argv) > 2 and argv[2] == 'preview'
    (out / '关键帧').mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for s in range(len(shots)):
        i = int((cuts[s] + cuts[s + 1]) / 2 * FPS)
        _frame(shots, cuts, i)[0].save(out / '关键帧' / f'镜头{s + 1:02d}.png')
    if preview:
        print('关键帧', len(shots), '张，', round(time.time() - t0, 1), '秒 →', out / '关键帧'); return
    n = int(round(cuts[-1] * FPS)); fr = out / '_frames'
    for sub in ('clean', 'label'): (fr / sub).mkdir(parents=True, exist_ok=True)
    for i in range(n):
        im, s = _frame(shots, cuts, i)
        im.save(fr / 'clean' / f'f{i:04d}.png'); _labeled(im.copy(), s, i / FPS, cuts, labels).save(fr / 'label' / f'f{i:04d}.png')
    from _ff import FF
    for sub, name in (('clean', '干净版'), ('label', '标注版')):
        subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(fr / sub / 'f%04d.png'), '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-crf', '14', '-r', str(FPS), str(out / f'{name}.mp4')], check=True)
    shutil.rmtree(fr)
    print('整条', n, '帧，', round(time.time() - t0, 1), '秒 →', out)
