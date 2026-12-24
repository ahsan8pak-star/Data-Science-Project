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

The GitHub Actions reads use an authenticated GitHub CLI (`gh`) when it is
installed; without `gh` they fall back to the public Actions API (or the same
API with GITHUB_TOKEN / GH_TOKEN if one is exported), which is rate-limited
but needs no CLI. The GitLab pipeline list is public and needs no token.
Exit codes: 0 for everything that
needs no person - not due, already current, no green commit in the scan
window, or a successful push; 1 for the cases that do need one - an
unreadable remote, a refused push, or any call that failed outright, because a
diverged backup is a decision for the owner and this script never forces. A
push is also re-read from each Backup push URL before it is reported, so a
mirror that did not move is exit 1 rather than a green line, and 130 when it
is stopped by hand. Every failure is reported as one line on stderr rather
than as a traceback, so a cron log stays readable.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKUP_REMOTE = "backup"
PROJECT_SLUG = "ahsan8pak-star/Data-Science-Project"
GITLAB_SLUG = "ahsan8pak-star%2FData-Science-Project"
GITHUB_API = "https://api.github.com"
PROJECT_MAIN = "refs/heads/main"
WINDOW_DAYS = 7
SCAN_LIMIT = 20

# Every call shares one ceiling: a hang cannot be reported, so it is bounded.
CALL_TIMEOUT = 60

# A push may be moving the whole object store, so it is allowed to run long.
PUSH_TIMEOUT = 600


def _git(*args):
    """
    Run git in the repository root and return stripped stdout.

    Raises CalledProcessError: every caller here treats a git failure as a
    stop, so the exception carries the stderr rather than being swallowed.
    """
    result = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        timeout=CALL_TIMEOUT,
    )
    return result.stdout.strip()


def _head(remote):
    """
    The main SHA of a remote name or of a push URL, or None if unreadable.

    Both spellings are accepted because the check after a push has to ask
    each push URL on its own: one `git push` to a remote carrying two URLs
    reports from a single command, and "both mirrors moved" is only a fact
    once each has been read back separately.
    """
    try:
        result = subprocess.run(
            ["git", "ls-remote", remote, PROJECT_MAIN],
            cwd=REPO_ROOT, capture_output=True, text=True,
            timeout=CALL_TIMEOUT,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    if result.returncode != 0:
        return None
    parts = result.stdout.split()
    return parts[0] if parts else None


def _push_urls(remote):
    """
    The URLs `git push <remote>` actually writes to, in order.

    `pushurl` first and the fetch URL only as a fallback: a remote declared
    with push URLs pushes to those alone, while a remote declared with a
    single URL pushes to it, and a helper that returned nothing for the
    second case would leave the verification below silently checking no
    mirror at all - a guard that cannot fail is worse than no guard.
    """
    for key in ("pushurl", "url"):
        result = subprocess.run(
            ["git", "config", "--get-all", f"remote.{remote}.{key}"],
            cwd=REPO_ROOT, capture_output=True, text=True,
            timeout=CALL_TIMEOUT,
        )
        urls = result.stdout.split()
        if result.returncode == 0 and urls:
            return urls
    return []


def _verify_push(candidate, urls):
    """
    Every push URL's `main`, read back and compared with what was pushed.

    Raises RuntimeError: a push that reached one mirror and not the other is
    the half-applied push the mirror guard exists to catch, and finding it
    here - before the run is reported as a success - is what makes the log
    say "verified" rather than "pushed". An unreadable URL is the same
    failure as a wrong one, because neither proves the mirror moved.
    """
    if not urls:
        raise RuntimeError(
            f"the {BACKUP_REMOTE} remote declares no push URL, so there is "
            "nothing the push could be verified against"
        )
    tips = {}
    for url in urls:
        tip = _head(url)
        if tip is None:
            raise RuntimeError(
                f"cannot read main from {url} after the push, so the mirror "
                "is unverified"
            )
        tips[url] = tip
    wrong = {url: tip for url, tip in tips.items() if tip != candidate}
    if wrong:
        detail = ", ".join(
            f"{url} holds {tip[:7]}" for url, tip in wrong.items()
        )
        raise RuntimeError(
            f"{detail} after a push of {candidate[:7]}; the mirrors are "
            "split, which needs a person rather than a retry"
        )
    return tips


def _objects_present(sha):
    """
    True when every object the commit's tree reaches resolves locally.

    Connectivity rather than a full `git fsck`: dangling objects are the
    normal debris of old fetches and are not a defect, while a missing blob
    or tree is exactly what "the files are complete" must mean. The commit
    is named as the root, so only what that snapshot needs is checked.
    """
    probe = subprocess.run(
        ["git", "fsck", "--connectivity-only", sha],
        cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
    )
    return probe.returncode == 0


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
            cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
        )
        return probe.returncode == 0

    if present():
        return True
    subprocess.run(
        ["git", "fetch", BACKUP_REMOTE, PROJECT_MAIN],
        cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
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
    try:
        probe = subprocess.run(
            ["git", "merge-base", "--is-ancestor", ancestor, descendant],
            cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
        )
    except (subprocess.SubprocessError, OSError):
        # An unreadable ancestry is not a safe answer, and "yes" would be the
        # wrong one to guess, so the caller is told the check could not run.
        raise RuntimeError(
            f"could not compare {ancestor[:7]} with {descendant[:7]} "
            "locally; refusing to push on an unknown ancestry"
        )
    return probe.returncode == 0


def _runs_green(runs):
    """True when the runs are all finished and the newest one succeeded."""
    if not runs:
        return False
    if not all(run.get("status") == "completed" for run in runs):
        return False
    newest = max(runs, key=lambda run: run.get("created_at", ""))
    return newest.get("conclusion") == "success"


def _github_runs_api(sha):
    """
    Read the Actions runs for `sha` from the public GitHub REST API.

    Used when `gh` is not installed, so the same check can run on a machine
    or WSL image that has no GitHub CLI. GITHUB_TOKEN or GH_TOKEN, when
    exported, raises the rate limit and is sent as a bearer token; it never
    goes into a URL or a log line.
    """
    url = f"{GITHUB_API}/repos/{PROJECT_SLUG}/actions/runs?head_sha={sha}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sync_backup",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, ValueError, OSError) as error:
        raise RuntimeError(
            f"GitHub could not list the Actions runs for {sha[:7]}: {error}"
        ) from error
    return payload.get("workflow_runs", [])


def _github_green(sha):
    """
    True when every Actions run for the commit finished, and the newest won.

    Two rules rather than one. The newest completed run decides, so a commit
    re-run to red after an early green is red; and no run may still be
    queued or in progress, so a commit whose verdict is not in yet is not a
    successful build. Reading "newest completed" alone would call a commit
    green while its own re-run was still running - green so far, which is
    the one word a repository whose job is to be recoverable cannot afford.

    A run left in flight holds the backup back rather than letting it move,
    which is the safe direction: the mirror window beside this turns a run
    that never finishes into a red suite, instead of a red build quietly
    becoming a recovery copy.

    The reads go through `gh` when it exists and fall back to the REST API
    when it does not, so Windows and WSL reach the same verdict. Both paths
    yield the same JSON shape and share `_runs_green`.
    """
    try:
        result = subprocess.run(
            [
                "gh", "api",
                f"repos/{PROJECT_SLUG}/actions/runs?head_sha={sha}",
            ],
            check=False, cwd=REPO_ROOT, capture_output=True, text=True,
            timeout=CALL_TIMEOUT,
        )
    except FileNotFoundError:
        runs = _github_runs_api(sha)
    else:
        if result.returncode != 0:
            raise RuntimeError(
                "GitHub CLI could not read the Actions runs for "
                f"{sha[:7]}: {result.stderr.strip()}"
            )
        try:
            runs = json.loads(result.stdout or "{}").get("workflow_runs", [])
        except ValueError as error:
            raise RuntimeError(
                "GitHub CLI returned unreadable JSON for "
                f"{sha[:7]}: {error}"
            ) from error
    return _runs_green(runs)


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
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            pipelines = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, ValueError, OSError) as error:
        # A network or decode failure must not read as "not green", which is
        # the one answer that would silently hold the backup back forever.
        raise RuntimeError(
            f"GitLab could not list the pipelines for {sha[:7]}: {error}"
        ) from error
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
        cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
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
        cwd=REPO_ROOT, timeout=PUSH_TIMEOUT,
    )
    if push.returncode != 0:
        print(
            f"sync_backup: push of {candidate[:7]} to {BACKUP_REMOTE} was "
            "refused; a diverged backup needs a person, not a retry",
            file=sys.stderr,
        )
        return 1

    """
    The push returned success, which is one command's word for two mirrors
    and no word at all for the files. Each URL is read back and the commit's
    whole object graph is resolved, so the line below reports what was
    checked rather than what was attempted.
    """
    try:
        urls = _push_urls(BACKUP_REMOTE)
        tips = _verify_push(candidate, urls)
        if not _objects_present(candidate):
            raise RuntimeError(
                f"not every object of {candidate[:7]} resolves locally, so "
                "the snapshot the backups were sent cannot be called "
                "complete"
            )
    except (RuntimeError, subprocess.SubprocessError, OSError) as error:
        print(f"sync_backup: {error}", file=sys.stderr)
        return 1

    subprocess.run(
        ["git", "fetch", BACKUP_REMOTE],
        cwd=REPO_ROOT, capture_output=True, timeout=CALL_TIMEOUT,
    )
    print(
        f"sync_backup: {backup_sha[:7]} -> {candidate[:7]} verified on all "
        f"{len(tips)} Backup push URLs with every object present: "
        f"{', '.join(tips)}"
    )
    return 0


def _entry(argv=None):
    """
    `main` with every escaped failure converted to the script's own one line.

    The returns inside `main` already describe every *expected* stop in words,
    so anything reaching here is an unexpected one, and the answer is always
    the same: a line a cron log can be read against, never a traceback. It is
    handled once here rather than at each call site because duplicating a
    handler is how one of them quietly stops being updated.
    """
    try:
        return main(argv)
    except KeyboardInterrupt:
        print("sync_backup: stopped by hand", file=sys.stderr)
        return 130
    except subprocess.TimeoutExpired as error:
        print(
            f"sync_backup: {' '.join(str(part) for part in error.cmd)} timed "
            f"out after {error.timeout}s; nothing was left half-pushed",
            file=sys.stderr,
        )
        return 1
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"sync_backup: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(_entry())

