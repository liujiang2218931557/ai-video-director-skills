"""只截观众在结果前能看到的原速片段。帧号从 0 数，before 这帧不进片。"""
import argparse
import json
from fractions import Fraction
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from _ff import FF, FP


def timing(video, stop):
    # 视频帧按显示顺序取时间。多读尾包，让有 B 帧的解码器吐完边界。
    data = subprocess.check_output([
        FP, "-v", "error", "-select_streams", "v:0", "-read_intervals", f"%+#{stop+64}",
        "-show_frames", "-show_entries", "frame=best_effort_timestamp_time:stream=r_frame_rate,duration",
        "-of", "json", str(video)])
    obj = json.loads(data)
    return [float(t["best_effort_timestamp_time"]) for t in obj["frames"]], obj["streams"][0]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("output", type=Path, help="新 MP4 文件，不能覆盖旧版")
    ap.add_argument("--start", type=int, default=0, help="第一帧，包含")
    ap.add_argument("--before", type=int, required=True, help="结果第一次出现的帧，不包含")
    ap.add_argument("--mute", action="store_true", help="只看画面，忽略声轨")
    args = ap.parse_args()
    src, out = args.video.resolve(), args.output.resolve()
    i, j = args.start, args.before
    if not src.is_file() or not 0 <= i < j:
        ap.error("查输入与帧号，要求 0 ≤ start < before。")
    if out.exists() or out.suffix.lower() != ".mp4" or not out.parent.is_dir():
        ap.error("输出必须是已有目录下未使用的 .mp4 文件名。")
    pts, stream = timing(src, j)
    if j >= len(pts) or any(a >= b for a, b in zip(pts[:j], pts[1:j+1])):
        ap.error("找不到目标帧或时间码倒退，先核显示帧号和源时间线。")
    t0, t1 = pts[i], pts[j]
    rate = stream["r_frame_rate"]
    fps = float(Fraction(rate))
    if fps <= 0 or any(abs(t-t0-k/fps) > .0011 for k,t in enumerate(pts[i:j+1])):
        ap.error("此段帧间距不均。按实际 PTS 核原片，别用固定帧率截看。")
    video = f"trim=start_frame={i}:end_frame={j},setpts=PTS-STARTPTS"
    audio = (["-an"] if args.mute else [
        "-map", "0:a:0?", "-af",
        f"atrim=start={t0:.6f}:end={t1:.6f},asetpts=PTS-({t0:.6f})/TB",
        "-c:a", "aac", "-b:a", "192k"])
    with TemporaryDirectory(dir=out.parent) as tmp:
        clip = Path(tmp) / "view.mp4"
        subprocess.run([FF, "-nostdin", "-v", "error", "-xerror", "-copyts",
                        "-i", str(src), "-map", "0:v:0", "-vf", video,
                        "-fps_mode:v", "cfr", "-r:v", rate,
                        "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                        "-threads", "6", "-pix_fmt", "yuv420p", *audio,
                        "-map_chapters", "-1", "-map_metadata", "-1",
                        "-movflags", "+faststart", str(clip)], check=True)
        actual, encoded = timing(clip, j-i)
        bad_pts = any(abs(a - (b-t0)) > .0011 for a, b in zip(actual, pts[i:j]))
        if len(actual) != j-i or abs(float(encoded["duration"])-(t1-t0)) > .0011 or bad_pts:
            ap.error("导出帧数或显示时刻与源片不符，未交付。")
        if out.exists():
            ap.error("目标已存在，请换名。")
        clip.rename(out)
    print(f"{out}  原片 [{i},{j})  共 {j-i} 帧  源时间 {t0:.6f}–{t1:.6f}s。仅核帧与时间，需看片。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, IndexError, KeyError, ValueError, ZeroDivisionError, subprocess.CalledProcessError) as err:
        raise SystemExit(f"结果前截看失败，核输入和 FFmpeg。{err}")
