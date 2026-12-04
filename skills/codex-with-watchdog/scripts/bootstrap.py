#!/usr/bin/env python3
"""Non-destructive new-project bootstrap and existing-project inspection.

This tool never claims roles, edits Git, registers WatchDog or sends messages.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


def git_root(repo: Path) -> Path:
    result = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
        text=True, capture_output=True, check=False, timeout=10,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise ValueError("The target is not a Git repository; initialize/clone it explicitly first.")
    root = Path(result.stdout.strip()).resolve()
    if root != repo:
        raise ValueError("--repo must name the Git root; refusing to write in a subdirectory.")
    return root


def inspect(root: Path) -> None:
    instructions = root / "AGENTS.md"
    reports = root / "doc" / "Progress"
    print(f"Git root: {root}")
    print(f"AGENTS.md: {'present' if instructions.is_file() else 'missing'}")
    print(f"Progress directory: {'present' if reports.is_dir() else 'missing'}")
    print("No role was claimed and no WatchDog runtime/provider binding was changed.")
    print("Inspect real role claims and current AGENTS.md before authoring a checkpoint.")


def initialize(root: Path, *, apply: bool) -> None:
    skill = Path(__file__).resolve().parent.parent
    specs = (
        (skill / "assets" / "AGENTS.new-project.md", root / "AGENTS.md"),
        (skill / "assets" / "PROGRESS_README.md", root / "doc" / "Progress" / "README.md"),
    )
    parent = root / "doc"
    reports = parent / "Progress"
    if any(path.is_symlink() for path in (parent, reports)):
        raise ValueError("Symlinked doc/Progress path: refusing initialization.")
    if any(dst.exists() or dst.is_symlink() for _src, dst in specs):
        raise ValueError("One or more starter files already exist; nothing was overwritten. Use inspect/join workflow.")
    if any(not src.is_file() for src, _dst in specs):
        raise ValueError("Packaged starter templates are unavailable.")
    if not apply:
        print("Dry run: would create AGENTS.md and doc/Progress/README.md.")
        print("Review/customize the starter contract and publish it separately; no role claim yet.")
        return
    # Exclusive creation, never a silent overwrite. Git operations remain human/agent-owned.
    reports.mkdir(parents=True, exist_ok=True)
    for src, dst in specs:
        with dst.open("x", encoding="utf-8", newline="\n") as output:
            output.write(src.read_text(encoding="utf-8"))
    print("Created starter files. Customize placeholders before publishing.")
    print("Next: verify roles, author the first checkpoint, and publish non-force under project policy.")
    print("WatchDog runtime discovery / Slack binding are NOT performed by this script.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inspect", "init"))
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--apply", action="store_true", help="Create starter files only in init mode")
    args = parser.parse_args(argv)
    try:
        root = git_root(args.repo.expanduser().resolve())
        if args.mode == "inspect":
            if args.apply:
                raise ValueError("--apply is only valid with init")
            inspect(root)
        else:
            initialize(root, apply=args.apply)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        print(f"Refused: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
