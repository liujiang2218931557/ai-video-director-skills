# Optional Windows Codex CLI helper, uses caller's account.
import os, re, shutil, subprocess, sys, tempfile
CODEX = os.environ.get("CODEX_BIN") or shutil.which("codex")
if not CODEX:
    sys.exit("Set CODEX_BIN or install Codex CLI.")
out, prompt_file, refs = sys.argv[1], sys.argv[2], sys.argv[3:]
if os.path.lexists(out):
    sys.exit("保留原图，请指定新的输出文件名。")
prompt = open(prompt_file, encoding="utf-8-sig").read()
head = ("Generate exactly one image with your built-in image generation tool. Do not write code or run scripts. "
        "If reference images are attached, use them as described below. When done, reply with the saved file path only.\n\n")
# 环境变量 CODEX_SEARCH=1 时开联网（--search 要放在 exec 前面，11/24 加：没有参考图、要它自己搜官方造型时用）
args = [CODEX] + (["--search"] if os.environ.get("CODEX_SEARCH") else []) + ["exec", "--skip-git-repo-check"]
if os.environ.get("CODEX_MODEL"):
    args += ["-m", os.environ["CODEX_MODEL"]]
for r in refs:
    args += ["-i", os.path.abspath(r)]
# -i 后面能跟多个文件，提示词放在命令行末尾会被当成图片吞掉，所以从标准输入喂进去
# 11/24 加：在空文件夹里跑。以前继承调用方的当前目录，Codex 会去读那边项目的 AGENTS.md、翻索引，白白多想好几分钟才出图
with tempfile.TemporaryDirectory(prefix="director-image-") as neutral:
    args += ["-C", neutral, "-s", "read-only"]
    r = subprocess.run(args, input=head + prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=neutral)
if r.returncode:
    sys.exit("Codex CLI failed; check local CLI settings.")
log = (r.stdout or "") + (r.stderr or "")
paths = re.findall(r"[A-Za-z]:\\[^\s`'\"]*generated_images\\[^\s`'\"]+?\.png", log)
if not paths:
    sys.exit("No Windows output PNG path reported. Check the CLI session.")
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(paths[-1], "rb") as src, open(out, "xb") as dst:
    shutil.copyfileobj(src, dst)
print("已生成：", out)
