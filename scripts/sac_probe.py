"""
Read-only verdict on whether Windows Application Control is refusing the
scikit-learn extension modules this repository's suite imports.

Observe only. Nothing here writes to the registry, allowlists a file or
otherwise asks Windows to change its mind: the check is an import, and the
answer is whatever the import did. That constraint is the whole point of
the probe - it exists so that a change in Smart App Control is noticed
without anybody having to touch Smart App Control to find out.

One representative module is checked per extension family. The OpenMP
helper is the one that failed first and took the whole suite down with it,
the isotonic kernel is the one that lingered longest, and the metrics
module carries the widest import chain, so it is the one most likely to
surface a refusal made further down rather than at itself.

A refusal is recorded against the extension Windows actually stopped, not
against the module that was asked for. The ImportError is raised by
whichever module did the importing, so importing the metrics module
surfaces "while importing _middle_term_computer:", and reporting the outer
name instead would claim a pure-Python file had been blocked. That is
exactly what this probe did on 22 December 2026, and it is the reading
that makes the control module look untrustworthy when the control was
never the problem.

Every observation is also appended to `sac_probe_observations.log` beside
this script. A verdict that survives only as the last JSON object cannot
show a block arising or lifting, which is the whole question with a
policy that reverses itself; one line a day turns the flapping into a
timeline. The file carries `.log`, so `.gitignore` already keeps it out
of the index. A log that cannot be written is reported on stderr and
never changes the verdict - the history is the lesser claim.

A missing or broken scikit-learn is not a verdict. It is an environment
fault, so it is reported on stderr with exit 2 rather than being read as
either state - the expensive mistake would be a machine with no wheel at
all announcing that Smart App Control had lifted.

Usage (pinned interpreter, from the repository root):

    .venv-win/Scripts/python.exe scripts/sac_probe.py

Prints one JSON object on stdout carrying the verdict, the extensions
that were refused, the modules that surfaced them and an observation
timestamp, so the caller never has to re-derive any of them from prose.
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

# The text Windows writes when Application Control refuses a binary: the
# only thing separating a policy block from an ordinary missing package.
BLOCKED_MARKER = "An Application Control policy has blocked this file"

# The shape of the sentence that names the file actually stopped, which is
# a different fact from the import that reported it.
STOPPED_NAME = re.compile(r"while importing ([A-Za-z0-9_.]+):")

MODULES = (
    "sklearn.utils._openmp_helpers",
    "sklearn.isotonic",
    "sklearn.metrics._classification",
)

OBSERVATIONS = Path(__file__).resolve().parent / "sac_probe_observations.log"


def stopped_extension(exc: ImportError, attempted: str) -> str:
    """
    The extension Windows stopped, falling back to the module asked for.

    Falling back matters more than it looks: if the sentence ever changes
    shape, recording the attempted import keeps the verdict usable at the
    cost of the precision, and a probe that reports *something* accurate
    about its own limits beats one that fails to report at all.
    """
    found = STOPPED_NAME.search(str(exc))
    return found.group(1) if found else attempted


def check() -> tuple[list[str], list[str], str | None]:
    """
    Import every module and return (stopped, raised_at, fault).

    Exactly one of the two lists is empty: a refusal is a verdict, anything
    else that raises is a fault in the check itself, and a check that cannot
    run has no business inventing an answer. The two lists stay parallel so
    a reader can pair each stopped extension with the import that surfaced
    it - the pairing is what distinguishes "this file is blocked" from "this
    file reaches a blocked file".
    """
    stopped: list[str] = []
    raised_at: list[str] = []
    for name in MODULES:
        try:
            importlib.import_module(name)
        except ImportError as exc:
            if BLOCKED_MARKER not in str(exc):
                return [], [], f"{name}: {type(exc).__name__}: {exc}"
            stopped.append(stopped_extension(exc, name))
            raised_at.append(name)
    return stopped, raised_at, None


def record(observed: str, payload: dict) -> None:
    """
    Append one line to the observation history beside this script.

    Never raises: an unwritable log is printed to stderr and the verdict
    still goes to stdout, because the probe's job is to answer the question
    and keeping a history is a convenience laid over the top of it.
    """
    if payload["refused"]:
        detail = ", ".join(
            f"{ext} (via {mod})"
            for ext, mod in zip(payload["refused"], payload["raised_at"])
        )
    else:
        detail = "-"
    try:
        with OBSERVATIONS.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(f"{observed} {payload['verdict']} {detail}\n")
    except OSError as exc:
        print(f"sac_probe: observation log unavailable: {exc}", file=sys.stderr)


def main() -> int:
    stopped, raised_at, fault = check()
    if fault is not None:
        print(f"sac_probe: check could not run: {fault}", file=sys.stderr)
        return 2
    observed = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "verdict": "VERDICT-BLOCKED" if stopped else "VERDICT-OK",
        "refused": stopped,
        "raised_at": raised_at,
        "checked": list(MODULES),
        "observed": observed,
    }
    record(observed, payload)
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())

