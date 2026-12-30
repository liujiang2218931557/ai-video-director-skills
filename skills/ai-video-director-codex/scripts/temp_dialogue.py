# -*- coding: utf-8 -*-
"""给白模小样配临时台词音轨：照提示词台词表的起止秒，用 Windows 自带 TTS 念出来，摆到时间轴上，再合进白模视频。
只为听节奏紧不紧，不是成片配音。

用法：python temp_dialogue.py 台词表.tsv 输出.wav [白模.mp4 输出.mp4]
台词表.tsv 一行一句：开始秒<TAB>结束秒<TAB>台词<TAB>声音(可省，en=英文女声 Zira，zh=中文 Huihui，默认 en)
  # 开头的行是注释。念得比给的秒数长，会自动加快语速塞进去，并打印提醒（说明这句秒数给少了）。
"""
import os
import subprocess
import sys
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _ff import FF as FFMPEG

VOICE = {"en": "Microsoft Zira Desktop", "zh": "Microsoft Huihui Desktop"}


def say(text, voice, rate, out):
    ps = (
        "Add-Type -AssemblyName System.Speech;"
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        f"$s.SelectVoice('{voice}');$s.Rate={rate};"
        f"$s.SetOutputToWaveFile('{out}');"
        f"$s.Speak([IO.File]::ReadAllText('{out}.txt'));$s.Dispose()"
    )
    with open(out + ".txt", "w", encoding="utf-8") as f:
        f.write(text)
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    os.remove(out + ".txt")
    with wave.open(out) as w:
        return w.getnframes() / w.getframerate()


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    rows = []
    for line in open(sys.argv[1], encoding="utf-8-sig"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        rows.append((float(p[0]), float(p[1]), p[2], (p[3].strip() if len(p) > 3 and p[3].strip() else "en")))
    targets = [sys.argv[2]] + ([sys.argv[4]] if len(sys.argv) >= 5 else [])
    if not rows or any(t0 < 0 or t1 <= t0 for t0,t1,*_ in rows):
        sys.exit("请核对台词表的行数与起止时刻。")
    if any(os.path.lexists(x) for x in targets) or len(set(map(os.path.abspath, targets))) < len(targets):
        sys.exit("保留已有文件，请给每个输出指定独立的新路径。")
    with tempfile.TemporaryDirectory(prefix="tts_", dir=os.environ.get("TEMP")) as tmp:
        return render(rows, tmp)


def render(rows, tmp):
    inputs, filters = [], []
    for i, (t0, t1, text, lang) in enumerate(rows):
        out = os.path.join(tmp, f"{i:02d}.wav")
        rate, dur = 0, say(text, VOICE.get(lang, VOICE["en"]), 0, out)
        while dur > (t1 - t0) and rate < 6:
            rate += 2
            dur = say(text, VOICE.get(lang, VOICE["en"]), rate, out)
        flag = "  ⚠ 秒数不够，加速了也塞不下" if dur > (t1 - t0) else ("  （加速才塞下）" if rate else "")
        print(f"{t0:5.1f}–{t1:5.1f}s 给 {t1 - t0:.1f}s，念 {dur:.1f}s：{text}{flag}")
        inputs += ["-i", out]
        filters.append(f"[{i}:a]adelay={int(t0 * 1000)}:all=1[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(rows))) + f"amix=inputs={len(rows)}:normalize=0[out]"
    subprocess.run([FFMPEG, "-v", "error", "-n", *inputs, "-filter_complex", ";".join(filters + [mix]),
                    "-map", "[out]", "-ar", "44100", sys.argv[2]], check=True)
    if len(sys.argv) >= 5:
        subprocess.run([FFMPEG, "-v", "error", "-n", "-i", sys.argv[3], "-i", sys.argv[2], "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", sys.argv[4]], check=True)
        print("合好了：", sys.argv[4])
    return 0


if __name__ == "__main__":
    sys.exit(main())
