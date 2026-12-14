"""
Recreate what a fresh clone cannot carry, before the suite runs.

Git records no empty directory, so a clone - and every CI runner starts from
one - can lack layout the guards expect to find. This script restores exactly
that set: the directory list below holds every path in the working copy with
no tracked file beneath it.

[AI-authored fix, Dec 2026] It used to restore 505 `university_courseworks/`
paths and one generated CSV as well, because the coursework's structure guards
needed a clone to look like a working copy. That tree and its suite moved to
the private coursework repository on 2 December 2026 and take the restore step
with them (its own copy of this script still lists them), so only the
portfolio's own empty directories remain here.

It is a no-op on a working copy that already has everything, so a local run
changes nothing. After the layout changes, refresh the list with:

    python scripts/restore_clone_content.py --regenerate
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Local-only subtrees that are never restored into a clone.
EXCLUDE = {
    ".git", ".venv-win", ".venv-wsl",
    "__pycache__", ".pytest_cache", ".ipynb_checkpoints",
}

# Every directory a clone would lack, one per line; see --regenerate.
DIRS = """
data
data/sandbox
htmlcov
postgresql
postgresql/sandbox
"""

"""
The generated coursework CSV used to be written here as well. It moved with
the coursework to the private repository on 2 December 2026, whose copy of
this script still carries the entry, so nothing is generated in a clone now.
"""


def _tracked_dirs():
    """Directories that contain at least one tracked file, recursively."""
    try:
        listed = subprocess.run(
            ["git", "ls-files"],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        ).stdout.splitlines()
    except subprocess.CalledProcessError as error:
        raise SystemExit(
            f"restore_clone_content: git ls-files failed with "
            f"{error.returncode}; the layout cannot be derived"
        ) from None
    except OSError as error:
        raise SystemExit(
            f"restore_clone_content: cannot run git to list tracked files: "
            f"{error}"
        ) from None
    dirs = set()
    for name in listed:
        for parent in Path(name).parents:
            if str(parent) != ".":
                dirs.add(parent.as_posix())
    return dirs


def _scan_dirs():
    """Directories in this working copy that no tracked file sits beneath."""
    tracked = _tracked_dirs()
    found = []
    for dirpath, dirnames, _ in os.walk(REPO_ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE]
        rel = Path(dirpath).relative_to(REPO_ROOT).as_posix()
        if rel != "." and rel not in tracked:
            found.append(rel)
    return sorted(found)


def _restore():
    """
    Create whatever is missing; return the created and the failed paths.

    A path that cannot be created is recorded rather than raised, so one
    unwritable entry does not hide the rest. It is still returned as a
    failure, because CI reads this script's exit code as the claim that the
    layout is present - a silent success would let the structure guards fail
    later for a reason nobody had been told about.
    """
    created = []
    failed = []
    for rel in DIRS.splitlines():
        rel = rel.strip()
        if not rel:
            continue
        target = REPO_ROOT / rel
        if not target.is_dir():
            try:
                target.mkdir(parents=True, exist_ok=True)
            except OSError as error:
                failed.append((rel, error))
                continue
            created.append(rel)
    return created, failed


def _regenerate():
    """Rewrite the DIRS block from the current working copy."""
    current = "\n".join(_scan_dirs())
    try:
        text = Path(__file__).read_text(encoding="utf-8")
    except OSError as error:
        raise SystemExit(
            f"restore_clone_content: cannot read the script it rewrites: "
            f"{error}"
        ) from None
    updated = re.sub(
        r'DIRS = """.*?"""',
        lambda _: 'DIRS = """\n' + current + '\n"""',
        text, count=1, flags=re.S,
    )
    try:
        Path(__file__).write_text(updated, encoding="utf-8", newline="\n")
    except OSError as error:
        raise SystemExit(
            f"restore_clone_content: cannot write the DIRS block: {error}"
        ) from None
    return len(current.splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--regenerate", action="store_true",
        help="rescan the working copy and rewrite the DIRS list",
    )
    args = parser.parse_args(argv)
    if args.regenerate:
        print(f"DIRS now lists {_regenerate()} directories")
        return 0
    created, failed = _restore()
    if created:
        print(f"restored {len(created)} path(s) a clone lacks:")
        for rel in created:
            print(f"  {rel}")
    elif not failed:
        print("nothing to restore: this working copy already has every path")
    for rel, error in failed:
        print(
            f"restore_clone_content: cannot create {rel}: {error}",
            file=sys.stderr,
        )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

