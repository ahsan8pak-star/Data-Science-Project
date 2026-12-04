"""
Weekly sync of the two Backup mirrors to the last build that passed both CIs.

The Backup repositories are deliberately not pushed with the Project mirrors:
`origin` carries only the two Project push URLs, so an ordinary push updates
the public face alone. The Backups move on their own cycle instead - weekly,
and only to a commit whose GitHub Actions run and GitLab pipeline are both
green, so a red commit never reaches the repositories whose job is to be
recoverable.

The date gate is derived from the backup tip itself rather than from a state
file: a tip younger than the window means the week is not up, a tip older than
it means the sync is due or overdue. There is nothing to store and nothing to
corrupt, and a clone that has never run the script still computes the right
answer. The gate opens at seven days; the mirror guard beside it allows ten,
so one missed week reads as a late sync rather than a red suite.

Usage (pinned interpreter, from the repository root):

    .venv-win/Scripts/python.exe scripts/sync_backup.py [--dry-run]

Requires an authenticated GitHub CLI (`gh`) for the Actions reads; the GitLab
pipeline list is public and needs no token. Exit codes: 0 for everything that
needs no person - not due, already current, no green commit in the scan
window, or a successful push; 1 for the cases that do need one - an
unreadable remote or a refused push, because a diverged backup is a decision
for the owner and this script never forces.
"""

import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKUP_REMOTE = "backup"
PROJECT_SLUG = "ahsan8pak-star/Data-Science-Project"
GITLAB_SLUG = "ahsan8pak-star%2FData-Science-Project"
PROJECT_MAIN = "refs/heads/main"
WINDOW_DAYS = 7
SCAN_LIMIT = 20


def _git(*args):
    """
    Run git in the repository root and return stripped stdout.

    Raises CalledProcessError: every caller here treats a git failure as a
    stop, so the exception carries the stderr rather than being swallowed.
    """
    result = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    )
    return result.stdout.strip()


def _head(remote):
    """The remote's main SHA over SSH, or None when it cannot be read."""
    result = subprocess.run(
        ["git", "ls-remote", remote, PROJECT_MAIN],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    parts = result.stdout.split()
    return parts[0] if parts else None


def _ensure_object(sha):
    """
    True when the commit is in the local object store, fetching it if not.

    The backup tip is normally an ancestor of local main and therefore
    already present; the fetch covers a tip that was updated elsewhere, which
    is exactly the case the divergence check has to see rather than skip.
    """
    def present():
        probe = subprocess.run(
            ["git", "cat-file", "-e", f"{sha}^{{commit}}"],
            cwd=REPO_ROOT, capture_output=True,
        )
        return probe.returncode == 0

    if present():
        return True
    subprocess.run(
        ["git", "fetch", BACKUP_REMOTE, PROJECT_MAIN],
        cwd=REPO_ROOT, capture_output=True,
    )
    return present()


def _tip_epoch(sha):
    """The committer date of a commit, as epoch seconds."""
    return int(_git("show", "-s", "--format=%ct", sha))


def _is_due(tip_epoch, now=None, window_days=WINDOW_DAYS):
    """
    True when the backup tip is at least `window_days` old.

    Pure arithmetic, so the weekly policy is assertable without a clock, a
    network or a repository: the gate is a property of the tip's date alone.
    """
    if now is None:
        now = time.time()
    return (now - tip_epoch) >= window_days * 86400


def _is_ancestor(ancestor, descendant):
    """True when `ancestor` is reachable from `descendant` (fast-forwardable)."""
    probe = subprocess.run(
        ["git", "merge-base", "--is-ancestor", ancestor, descendant],
        cwd=REPO_ROOT, capture_output=True,
    )
    return probe.returncode == 0


def _github_green(sha):
    """
    True when the newest completed Actions run for the commit succeeded.

    Newest completed run rather than any run: a commit re-run to red after
    an early green is red, and the backup must not take it.
    """
    result = subprocess.run(
        [
            "gh", "api", f"repos/{PROJECT_SLUG}/actions/runs?head_sha={sha}",
            "--jq",
            '[.workflow_runs[] | select(.status == "completed")] '
            "| sort_by(.created_at) | last | .conclusion",
        ],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "GitHub CLI could not read the Actions runs for "
            f"{sha[:7]}: {result.stderr.strip()}"
        )
    return result.stdout.strip().strip('"') == "success"


def _gitlab_green(sha):
    """
    True when the newest pipeline GitLab ran for the commit succeeded.

    The Project pipeline list is public, so this reads it anonymously; the
    newest-first rule matches the GitHub check above for the same reason.
    """
    url = (
        "https://gitlab.com/api/v4/projects/"
        f"{GITLAB_SLUG}/pipelines?sha={sha}"
    )
    request = urllib.request.Request(url, headers={"User-Agent": "sync_backup"})
    with urllib.request.urlopen(request, timeout=30) as response:
        pipelines = json.loads(response.read().decode("utf-8"))
    if not pipelines:
        return False
    newest = max(pipelines, key=lambda pipeline: pipeline.get("created_at", ""))
    return newest.get("status") == "success"


def _newest_successful(commits, github_ok=None, gitlab_ok=None):
    """
    The first commit in `commits` (newest first) green on both CIs, else None.

    The checkers are parameters so the policy - newest first, both CIs
    required, stop at the scan limit - can be asserted without a network.
    """
    github_ok = _github_green if github_ok is None else github_ok
    gitlab_ok = _gitlab_green if gitlab_ok is None else gitlab_ok
    for sha in commits:
        if github_ok(sha) and gitlab_ok(sha):
            return sha
    return None


def _recent_commits(limit=SCAN_LIMIT):
    """The newest `limit` commits of the fetched Project main, newest first."""
    return _git("rev-list", "-n", str(limit), "origin/main").split()


def main(argv=None):
    """Run one sync cycle; see the module docstring for the exit contract."""
    parser = argparse.ArgumentParser(
        description="fast-forward the Backup mirrors to the last green build",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="report the candidate commit without pushing anything",
    )
    args = parser.parse_args(argv)

    fetched = subprocess.run(
        ["git", "fetch", "origin", "main"],
        cwd=REPO_ROOT, capture_output=True,
    )
    if fetched.returncode != 0:
        print(
            "sync_backup: cannot fetch origin main, so nothing was checked",
            file=sys.stderr,
        )
        return 1

    backup_sha = _head(BACKUP_REMOTE)
    if backup_sha is None:
        print(
            f"sync_backup: cannot read {BACKUP_REMOTE}/main over SSH; "
            "the backup state is unknown, so nothing was pushed",
            file=sys.stderr,
        )
        return 1

    if not _ensure_object(backup_sha):
        print(
            f"sync_backup: backup tip {backup_sha[:7]} is neither local nor "
            "fetchable; refusing to guess at a divergence",
            file=sys.stderr,
        )
        return 1

    tip_epoch = _tip_epoch(backup_sha)
    age_days = int((time.time() - tip_epoch) // 86400)
    if not _is_due(tip_epoch):
        print(
            f"sync_backup: not due; backup tip {backup_sha[:7]} is "
            f"{age_days} days old, window is {WINDOW_DAYS}"
        )
        return 0

    try:
        commits = _recent_commits()
        candidate = _newest_successful(commits)
    except (RuntimeError, OSError, ValueError) as error:
        print(f"sync_backup: {error}", file=sys.stderr)
        return 1

    if candidate is None:
        print(
            f"sync_backup: none of the last {len(commits)} commits is green "
            f"on both CIs; backup stays at {backup_sha[:7]}"
        )
        return 0
    if candidate == backup_sha:
        print(
            f"sync_backup: backup already holds the newest green build "
            f"({backup_sha[:7]})"
        )
        return 0
    if not _is_ancestor(backup_sha, candidate):
        print(
            f"sync_backup: backup tip {backup_sha[:7]} is not an ancestor of "
            f"the candidate {candidate[:7]} - the backups have diverged, "
            "which is the owner's decision to resolve, not this script's",
            file=sys.stderr,
        )
        return 1

    if args.dry_run:
        print(
            f"sync_backup: dry run; would move {backup_sha[:7]} -> "
            f"{candidate[:7]} on both Backup mirrors"
        )
        return 0

    push = subprocess.run(
        ["git", "push", BACKUP_REMOTE, f"{candidate}:main"],
        cwd=REPO_ROOT,
    )
    if push.returncode != 0:
        print(
            f"sync_backup: push of {candidate[:7]} to {BACKUP_REMOTE} was "
            "refused; a diverged backup needs a person, not a retry",
            file=sys.stderr,
        )
        return 1

    subprocess.run(
        ["git", "fetch", BACKUP_REMOTE],
        cwd=REPO_ROOT, capture_output=True,
    )
    print(
        f"sync_backup: {backup_sha[:7]} -> {candidate[:7]} on both Backup "
        "mirrors (GitHub Backup and GitLab Backup)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

