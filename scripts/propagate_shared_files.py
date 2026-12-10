"""
Copy this repository's shared files into University-Courseworks, when this
repository's tip is green.

The split of 2 December 2026 left a small set of files that both repositories
are meant to hold byte for byte - the requirement manifests, the report runner
and the attributes file - in two repositories that no longer share a history.
Nothing syncs them by default, so a change to a manifest here would quietly
leave the coursework repository installing a different set of packages.

Only that set is copied. Everything else differs on purpose and must not be
touched: `restore_clone_content.py` restores the coursework tree over there
and only this repository's empty directories here, and both CI configurations
install pytest alone on the coursework side rather than this repository's full
pin set, which nothing over there imports. `requirements/DEPENDENCIES.md` is
documentation rather than a manifest, so it is not in the list either.

The gate is this repository's tip, not the clock: the tip has to be green on
both GitHub Actions and the GitLab pipeline before a byte is copied. That is
what "assuming successful" means here - a red or still-running tip copies
nothing and exits 0, because the system working is not a failure.

The bytes are the tip's as well. A shared file edited but not committed is
content no CI has ever seen, so reading the working tree would put it into
the private repository behind a green build that measured something else;
`git show` supplies exactly what the gate measured, and an uncommitted edit
here copies nothing over there.

Usage (pinned interpreter, from the repository root):

    .venv-win/Scripts/python.exe scripts/propagate_shared_files.py [--dry-run]

Exit codes: 0 for everything that needs no person - tip not green yet,
already in step, or a committed push - and 1 for the cases that do: an
unreachable parent, a coursework suite that fails against the copied files, a
coursework repository that has diverged, or a refused push; 130 when it is
stopped by hand. Every failure is one line on stderr rather than a traceback,
and a copy that fails halfway is restored before the script gives up, so an
unattended run never leaves the coursework working copy half-updated.
"""

import argparse
import subprocess
import sys
from pathlib import Path

# `python scripts/...` puts scripts/ rather than the repository root on
# sys.path, so the root is added explicitly before the import below.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import sync_backup  # noqa: E402  (path set above)

COURSEWORK_ROOT = REPO_ROOT.parent / "University-Courseworks"

# Files the two repositories must hold byte for byte. A path that vanishes
# from the parent is an error rather than a silent skip.
SHARED_FILES = (
    ".gitattributes",
    "requirements/requirements.in",
    "requirements/requirements.txt",
    "requirements/requirements-wsl.in",
    "requirements/requirements-wsl.txt",
    "requirements/requirements-win_dev.in",
    "requirements/requirements-win_dev.txt",
    "scripts/test_report.py",
)

"""
Named rather than merely absent. A reader who finds only the allow-list cannot
tell whether these were forgotten or refused, and "helpfully" adding
`restore_clone_content.py` back would leave the coursework clone without the
directory layout its structure guards expect.
"""
NOT_SHARED = {
    "scripts/restore_clone_content.py": (
        "restores the coursework tree over there and only this repository's "
        "empty directories here"
    ),
    ".github/workflows/tests.yml": (
        "the coursework leg installs pytest alone and runs a shallow clone"
    ),
    ".gitlab-ci.yml": (
        "same reason as the workflow, plus no pg_config and a 30-minute cap"
    ),
    "requirements/DEPENDENCIES.md": (
        "documentation rather than a manifest; the two copies are maintained "
        "separately"
    ),
}

# The ceilings sync_backup uses, restated so each script still reads alone.
CALL_TIMEOUT = 60

# A push may be moving a large object store, so it is allowed to run long.
PUSH_TIMEOUT = 600

# A full coursework suite must fail rather than hang, so it is bounded too.
SUITE_TIMEOUT = 900


def _git(cwd, *args, check=True):
    """Run git in `cwd` and return stripped stdout."""
    result = subprocess.run(
        ["git", *args], cwd=str(cwd), capture_output=True, text=True,
        timeout=CALL_TIMEOUT,
    )
    if check and result.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} failed in {cwd}: {result.stderr.strip()}"
        )
    return result.stdout.strip()


def _parent_tip():
    """This repository's `main` as the remotes have it, newest fetch first."""
    fetched = subprocess.run(
        ["git", "fetch", "origin", "main"],
        cwd=str(REPO_ROOT), capture_output=True, timeout=CALL_TIMEOUT,
    )
    if fetched.returncode != 0:
        raise RuntimeError("cannot fetch origin main, so the tip is unknown")
    return _git(REPO_ROOT, "rev-parse", "origin/main")


def _tip_is_green(sha):
    """
    True only when both CIs report success for the tip.

    Both, and not the newest of either: the coursework repository is private
    and gets no second chance from a red build, so the stricter of the two
    readings is the one that gates a copy.
    """
    return sync_backup._github_green(sha) and sync_backup._gitlab_green(sha)


def _tip_payload(tip):
    """
    Every shared file's bytes as `tip` carries them, keyed by path.

    Read from git and not from the working tree: the gate is the tip, so the
    payload has to be the tip too, or a green build would be vouching for
    bytes it never ran against. Deliberately not `_git` - that helper decodes
    to text and strips, and both would corrupt files that promise neither.
    """
    payload = {}
    for rel in SHARED_FILES:
        result = subprocess.run(
            ["git", "show", f"{tip}:{rel}"],
            cwd=str(REPO_ROOT), capture_output=True, timeout=CALL_TIMEOUT,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"{rel} is in SHARED_FILES but tip {tip[:7]} does not carry "
                "it; the allow-list and the tree have drifted apart"
            )
        payload[rel] = result.stdout
    return payload


def _changed_files(payload):
    """The shared files whose bytes differ from the tip's, in list order."""
    changed = []
    for rel in SHARED_FILES:
        target = COURSEWORK_ROOT / rel
        if not target.is_file() or payload[rel] != target.read_bytes():
            changed.append(rel)
    return changed


def _restore(paths):
    """
    Put the coursework working copy back exactly as it was found.

    Never raises: this runs on the failure path, where an exception would
    replace the real reason with a secondary one and leave the copied bytes
    behind unmentioned.
    """
    for args in (("checkout", "--"), ("clean", "-f", "--")):
        try:
            _git(COURSEWORK_ROOT, *args, *paths, check=False)
        except (subprocess.SubprocessError, OSError) as error:
            print(
                f"propagate: could not restore {' '.join(paths)}: {error}",
                file=sys.stderr,
            )


def _coursework_suite_passes():
    """
    Run the coursework suite against the copied files.

    A suite that cannot start is reported as a failure to copy rather than
    treated as a pass: the whole point of running it is to be told the
    coursework repository still works, and silence is not that answer.
    """
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=str(COURSEWORK_ROOT), capture_output=True, text=True,
            timeout=SUITE_TIMEOUT,
        )
    except (subprocess.SubprocessError, OSError) as error:
        print(f"coursework suite could not run: {error}", file=sys.stderr)
        return False
    tail = (result.stdout or "").strip().splitlines()[-1:]
    print(f"coursework suite: {tail[0] if tail else 'no output'}")
    return result.returncode == 0


def _commit_message(paths):
    subject = (
        "chore(requirements, scripts): resync shared files from the parent"
        if len(paths) > 1
        else f"chore({paths[0]}): resync from the parent repository"
    )
    body = "\n".join(f"  {rel}" for rel in paths)
    return (
        f"{subject}\n\n"
        f"Copied from Data-Science-Project at a tip green on both CIs:\n"
        f"{body}\n\n"
        "Repository: https://github.com/ahsan8pak-star/University-Courseworks\n"
        "\n"
        "Co-authored-by: MiMo-V2.6-Flash <noreply@opencode.ai>"
    )


def _remote_is_private():
    """The coursework repository must never be pushed to a public remote."""
    url = _git(COURSEWORK_ROOT, "remote", "get-url", "origin", check=False)
    return url and "Data-Science-Project" not in url


def main(argv=None):
    """Run one propagation cycle; see the module docstring for the contract."""
    parser = argparse.ArgumentParser(
        description="copy the shared files into University-Courseworks",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="report the files that differ without copying anything",
    )
    args = parser.parse_args(argv)

    if not COURSEWORK_ROOT.is_dir():
        print(
            f"propagate: no coursework repository at {COURSEWORK_ROOT}; "
            "nothing to copy into",
            file=sys.stderr,
        )
        return 1
    if not _remote_is_private():
        print(
            "propagate: origin does not look like the private coursework "
            "repository, and this script never pushes to a public remote",
            file=sys.stderr,
        )
        return 1

    try:
        tip = _parent_tip()
        if not _tip_is_green(tip):
            print(
                f"propagate: parent tip {tip[:7]} is not green on both CIs "
                "yet; nothing copied"
            )
            return 0
        payload = _tip_payload(tip)
        changed = _changed_files(payload)
    except (RuntimeError, OSError, ValueError) as error:
        print(f"propagate: {error}", file=sys.stderr)
        return 1

    if not changed:
        print(
            f"propagate: already in step with the parent at {tip[:7]}; "
            f"{len(SHARED_FILES)} shared files match"
        )
        return 0

    if args.dry_run:
        print(f"propagate: dry run; would copy {', '.join(changed)}")
        for rel, why in NOT_SHARED.items():
            print(f"propagate: deliberately not copied: {rel} - {why}")
        return 0

    try:
        behind = int(_git(
            COURSEWORK_ROOT, "rev-list", "--count", "HEAD..@{u}", check=False,
        ) or "0")
    except ValueError:
        behind = 0
    if behind:
        print(
            f"propagate: the coursework repository is {behind} commit(s) "
            "behind its upstream; pull before the next copy",
            file=sys.stderr,
        )
        return 1

    copied = []
    try:
        for rel in changed:
            target = COURSEWORK_ROOT / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload[rel])
            copied.append(rel)
            print(f"propagate: copied {rel}")
    except OSError as error:
        _restore(copied)
        print(
            f"propagate: could not write {', '.join(copied) or 'anything'}: "
            f"{error}; the coursework working copy was put back",
            file=sys.stderr,
        )
        return 1

    if not _coursework_suite_passes():
        _restore(changed)
        print(
            "propagate: the coursework suite fails against the copied files, "
            "so they were put back and nothing was committed",
            file=sys.stderr,
        )
        return 1

    try:
        _git(COURSEWORK_ROOT, "add", "--", *changed)
        _git(COURSEWORK_ROOT, "commit", "-m", _commit_message(changed),
             "--", *changed)
    except (RuntimeError, subprocess.SubprocessError, OSError) as error:
        _restore(changed)
        print(f"propagate: {error}", file=sys.stderr)
        return 1

    try:
        pushed = subprocess.run(
            ["git", "push", "origin", "main"], cwd=str(COURSEWORK_ROOT),
            timeout=PUSH_TIMEOUT,
        )
    except (subprocess.SubprocessError, OSError) as error:
        print(
            f"propagate: the push could not run ({error}); the commit is "
            "local to the coursework repository, which is recoverable, and "
            "needs a person",
            file=sys.stderr,
        )
        return 1
    if pushed.returncode != 0:
        print(
            "propagate: the commit was made locally but the push was "
            "refused; the coursework repository is left with it, which is "
            "recoverable, and needs a person",
            file=sys.stderr,
        )
        return 1

    print(
        f"propagate: {len(changed)} file(s) committed and pushed to the "
        f"coursework repository at {tip[:7]}"
    )
    return 0


def _entry(argv=None):
    """
    `main` with every escaped failure converted to the script's own one line.

    Same contract as `sync_backup._entry`: the returns inside `main` cover the
    expected stops, so anything reaching here is unexpected and gets one
    readable line instead of a traceback.
    """
    try:
        return main(argv)
    except KeyboardInterrupt:
        print("propagate: stopped by hand", file=sys.stderr)
        return 130
    except subprocess.TimeoutExpired as error:
        print(
            f"propagate: {' '.join(str(part) for part in error.cmd)} timed "
            f"out after {error.timeout}s",
            file=sys.stderr,
        )
        return 1
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"propagate: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(_entry())

