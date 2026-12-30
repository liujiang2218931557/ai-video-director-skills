import os, subprocess
FF = os.environ.get("FFMPEG") or "ffmpeg"
FP = os.environ.get("FFPROBE") or os.path.join(os.path.dirname(FF), "ffprobe.exe" if os.name=="nt" else "ffprobe")

def duration(path):
    out = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)
