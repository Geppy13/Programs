"""Copy safe, packaged sample files into the workspace inbox.

Existing user files are never replaced; any same-name sample is skipped.
"""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent


def prepare_demo(sample: Path = ROOT / "samples" / "inbox",
                 inbox: Path = ROOT / "workspace" / "inbox") -> int:
    inbox.mkdir(parents=True, exist_ok=True)
    copied = 0
    for file in sorted(sample.iterdir()):
        if not file.is_file() or file.is_symlink():
            continue
        target = inbox / file.name
        if target.exists():
            continue
        shutil.copy2(file, target)
        copied += 1
    return copied


if __name__ == "__main__":
    count = prepare_demo()
    print(f"Added {count} sample files to {ROOT / 'workspace' / 'inbox'}")
    print("Run: python run_organizer.py --dry-run")
    print("Then: python run_organizer.py --once")
