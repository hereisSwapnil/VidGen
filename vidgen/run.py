"""Cross-platform entry point after setup."""

import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
python = root.parent / "runtime" / "render" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if sys.argv[1:] in (["-h"], ["--help"]):
    python = sys.executable
if not Path(python).exists():
    sys.exit(
        f'Missing render runtime. Run {sys.executable} "{root / "setup_runtime.py"}" '
        "(add --render-only for asset work)."
    )
sys.exit(subprocess.call([python, "-B", root / "vidgen.py", *sys.argv[1:]]))
