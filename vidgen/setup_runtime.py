"""Install the render environment with uv. Full film setup also needs FFmpeg and installs Kokoro."""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
runtime = root.parent / "runtime"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--render-only", action="store_true", help="Asset authoring without Kokoro or FFmpeg")
args = parser.parse_args()
for tool in ("uv",) if args.render_only else ("uv", "ffmpeg", "ffprobe"):
    if not shutil.which(tool):
        sys.exit(f"Install {tool} on PATH and rerun setup_runtime.py")
native = sys.platform == "darwin" and platform.machine() == "arm64"
for name, fallback in [
    ("render", "requirements.txt"),
    ("voice", "speech-requirements.txt"),
]:
    if name == "voice" and args.render_only:
        continue
    env = runtime / name
    exe = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not exe.exists():
        subprocess.run(["uv", "venv", "--python", "3.12", env], check=True)
    req = root / (f"{name}-macos-arm64.lock" if native else fallback)
    subprocess.run(["uv", "pip", "install", "--python", exe, "-r", req], check=True)
    if name == "render":
        render = exe
if not args.render_only:
    subprocess.run([render, "-B", root / "vidgen.py", "doctor"], check=True)
if not (root / "Asset Library.html").is_file():
    subprocess.run([render, "-B", root / "vidgen.py", "library"], check=True)
