"""兼容旧的手动 scan 命令，实际检查只有一份。"""
from prompt_selfcheck_codex import main

if __name__ == "__main__":
    raise SystemExit(main())
