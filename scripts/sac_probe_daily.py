"""
Daily wrapper for `scripts/sac_probe.py`: keep the last verdict, and relay
only when the verdict moves.

Three rules shape this file, and each exists because the earlier probe
broke the rule it now enforces:

1. A quiet day costs no model turn. The verdict is compared against the
   state file and anything unchanged returns at once, so a machine that
   sits blocked for a week says nothing seven times rather than once a
   day.
2. The relay runs in the foreground and is bounded. `opencode run` blocks
   until the model turn ends, so the wrapper owns that wait and gives up
   after RELAY_TIMEOUT rather than hanging until whatever spawned it
   notices. The bound matters more than the number: a relay that outlives
   its caller used to be killed before it could record anything, and the
   state file then still held the old verdict, so the same change was
   reported again the next morning.
3. State is written only after delivery. A timeout or a non-zero exit
   leaves the old verdict in place, so the next run retries instead of
   silently recording a change that nobody was told about.

The relay is deliberately *not* detached. A detached child outlives the
wrapper, but it does so without a console, and `opencode run` posted its
message and then exited 3221225786 (STATUS_CONTROL_C_EXIT) every time it
was started that way - delivered, yet recorded as a failure, which is the
one combination that guarantees a daily repeat. Foreground exits 0.

The state file and the relay log sit beside this script and are already
ignored by `.gitignore` (`*.txt` and `*.log`), so they are durable without
ever being committed. The scripts themselves are tracked, which is the
whole reason for moving them out of `%TEMP%`: a server restart cleared that
directory on 20 December 2026 and took the probe with it, leaving the daily
automation firing at a file that no longer existed.

Usage (pinned interpreter, from the repository root):

    .venv-win/Scripts/python.exe scripts/sac_probe_daily.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OBSERVER = HERE / "sac_probe.py"
STATE = HERE / "sac_probe_state.txt"
RELAY_LOG = HERE / "sac_probe_relay.log"

# A session is named rather than left to `--continue`: a report that lands
# in whatever session happened to be last lands where nobody is watching.
SESSION = "ses_eb59abc84ffeY7sH3cePllzxY0"

# The interpreter that owns scikit-learn, so the probe imports the same
# installation the suite does rather than whatever `python` resolves to.
VENV_PYTHON = REPO / ".venv-win" / "Scripts" / "python.exe"

# Bounded below any plausible ceiling for the daily job: a relay that does
# not finish in time is logged and retried rather than killed from outside.
RELAY_TIMEOUT = 240


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")


def _log(message: str) -> None:
    with RELAY_LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(f"{_now()} {message}\n")


def python_exe() -> Path:
    """The interpreter that has scikit-learn installed in it."""
    return VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable)


def observe() -> dict | None:
    """Run the observer and return its JSON, or None if it could not run."""
    try:
        proc = subprocess.run(
            [str(python_exe()), str(OBSERVER)],
            cwd=str(REPO),
            capture_output=True,
            text=True,
            timeout=60,
            stdin=subprocess.DEVNULL,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        _log(f"observe failed: {exc}")
        return None
    if proc.returncode != 0:
        _log(f"observe exit {proc.returncode}: {proc.stderr.strip()}")
        return None
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        _log(f"observe returned unparseable output: {exc}")
        return None
    return payload if isinstance(payload, dict) else None


def read_state() -> str | None:
    try:
        return STATE.read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def write_state(verdict: str) -> None:
    STATE.write_text(verdict + "\n", encoding="utf-8", newline="\n")


def build_prompt(previous: str, current: str, refused: list[str]) -> str:
    names = ", ".join(refused) if refused else "none"
    return (
        "SAC probe notification - observe only, no action required. "
        f"Smart App Control's verdict on this machine moved from {previous} "
        f"to {current}. Modules refused by Application Control: {names}. "
        "Observed by scripts/sac_probe.py, which imports the modules and "
        "reports what happened; it changes no security setting. This is a "
        "record rather than a request, so reply without running a command."
    )


def deliver(previous: str, current: str, refused: list[str]) -> int:
    """Relay the change, and record the new verdict only once it lands."""
    exe = shutil.which("opencode")
    if exe is None:
        _log(f"relay skipped: opencode not on PATH; state stays {previous}")
        return 1
    prompt = build_prompt(previous, current, refused)
    try:
        proc = subprocess.run(
            [exe, "run", "--session", SESSION, prompt],
            cwd=str(REPO),
            capture_output=True,
            text=True,
            timeout=RELAY_TIMEOUT,
            stdin=subprocess.DEVNULL,
            check=False,
        )
    except subprocess.TimeoutExpired:
        _log(f"relay timed out after {RELAY_TIMEOUT}s; state stays {previous}")
        return 1
    except OSError as exc:
        _log(f"relay could not start: {exc}; state stays {previous}")
        return 1
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[:300]
        _log(f"relay exit {proc.returncode}; state stays {previous}: {detail}")
        return 1
    _log(f"delivered {previous} -> {current}")
    body = (proc.stdout or "").strip()
    if body:
        with RELAY_LOG.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(body + "\n")
    write_state(current)
    return 0


def main() -> int:
    payload = observe()
    if payload is None:
        return 2
    verdict = str(payload.get("verdict", "")).strip()
    if not verdict:
        _log("observe returned no verdict; nothing recorded")
        return 2

    refused = payload.get("refused") or []
    previous = read_state()
    if previous is None:
        # First run after the state was lost: record what is true now rather
        # than announcing a change a person has already been told about.
        write_state(verdict)
        _log(f"state initialised at {verdict}")
        return 0
    if previous == verdict:
        return 0
    return deliver(previous, verdict, refused)


if __name__ == "__main__":
    sys.exit(main())

