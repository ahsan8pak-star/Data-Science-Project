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
the isotonic kernel is the one that lingered longest, and the pure-Python
metrics module is a control: Application Control refuses binaries, so a
pure import should never be refused, and if it is then the marker check
below has stopped being trustworthy.

A missing or broken scikit-learn is not a verdict. It is an environment
fault, so it is reported on stderr with exit 2 rather than being read as
either state - the expensive mistake would be a machine with no wheel at
all announcing that Smart App Control had lifted.

Usage (pinned interpreter, from the repository root):

    .venv-win/Scripts/python.exe scripts/sac_probe.py

Prints one JSON object on stdout carrying the verdict, the modules that
were refused and an observation timestamp, so the caller never has to
re-derive any of them from prose.
"""

from __future__ import annotations

import importlib
import json
import sys
from datetime import UTC, datetime

# The text Windows writes when Application Control refuses a binary: the
# only thing separating a policy block from an ordinary missing package.
BLOCKED_MARKER = "An Application Control policy has blocked this file"

MODULES = (
    "sklearn.utils._openmp_helpers",
    "sklearn.isotonic",
    "sklearn.metrics._classification",
)


def check() -> tuple[list[str], str | None]:
    """
    Import every module and return (refused, fault).

    Exactly one of the two lists is empty: a refusal is a verdict, anything
    else that raises is a fault in the check itself, and a check that cannot
    run has no business inventing an answer.
    """
    refused: list[str] = []
    for name in MODULES:
        try:
            importlib.import_module(name)
        except ImportError as exc:
            if BLOCKED_MARKER in str(exc):
                refused.append(name)
            else:
                return [], f"{name}: {type(exc).__name__}: {exc}"
    return refused, None


def main() -> int:
    refused, fault = check()
    if fault is not None:
        print(f"sac_probe: check could not run: {fault}", file=sys.stderr)
        return 2
    payload = {
        "verdict": "VERDICT-BLOCKED" if refused else "VERDICT-OK",
        "refused": refused,
        "checked": list(MODULES),
        "observed": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())

