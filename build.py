"""Test the skill and refresh the offline library before packaging distributable files."""

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "vidgen"
ROOT_FILES = {
    "SKILL.md",
    "README.md",
    "Asset Library.html",
    "library.py",
    "run.py",
    "setup_runtime.py",
    "studio.py",
    "timeline.py",
    "vidgen.py",
    "voices.py",
    "requirements.txt",
    "speech-requirements.txt",
    "render-macos-arm64.lock",
    "voice-macos-arm64.lock",
}
FOLDERS = {
    "docs": {".md"},
    "references": {".md"},
    "engine": {".py", ".glsl", ".md", ".ttf", ".txt"},
    "fonts": {".ttf", ".txt"},
    "templates": {".py", ".md", ".json", ".txt"},
    "scripts": {".py"},
    "models": {".py"},
    "voices": {".json"},
    "tests": {".py"},
}
EXTRAS = {
    "templates/library.html.in",
    "notices/README.md",
    "notices/ENGINE-LICENSE",
    "notices/ENGINE-NOTICE",
    "examples/scarf/brief.json",
    "examples/scarf/story.json",
    "examples/scarf/credits.md",
    "examples/scarf/scene.py",
    "examples/santa/scene.py",
    "examples/packs/scene.py",
    "examples/longform/brief.json",
    "examples/longform/story.json",
    "examples/longform/plan.md",
    "examples/longform/scene.py",
}
OPTIONAL = set()


def package_files():
    for rel in sorted(ROOT_FILES | EXTRAS | OPTIONAL):
        path = SOURCE / rel
        if rel in OPTIONAL and not path.exists():
            print(f"Not packaged, file absent: {rel}")
            continue
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Missing or linked distribution file: {rel}")
        yield path
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SOURCE))
    from voices import VOICES, sample_path

    for preset in VOICES.values():
        path = sample_path(preset)
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Missing or linked sample: {path}")
        yield path
    for folder, suffixes in FOLDERS.items():
        directory = SOURCE / folder
        if not directory.is_dir() or directory.is_symlink():
            raise ValueError(f"Missing or linked distribution folder: {folder}")
        for path in sorted(directory.rglob("*")):
            if any(
                p.startswith(".") or p == "__pycache__"
                for p in path.relative_to(SOURCE).parts
            ):
                continue
            if path.is_file() and not path.is_symlink() and path.suffix in suffixes:
                yield path


def main():
    subprocess.run([sys.executable, SOURCE / "run.py", "library"], check=True)
    target = BASE / "VidGen.zip"
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        draft = Path(tmp) / target.name
        with zipfile.ZipFile(draft, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in package_files():
                archive.write(path, path.relative_to(BASE))
        with zipfile.ZipFile(draft) as archive:
            bad = archive.testzip()
            if bad:
                raise ValueError(f"Archive verification failed for {bad}")
            count = len(archive.namelist())
        draft.replace(target)
    print(f"Packaged {count} files in {target}")


if __name__ == "__main__":
    main()
