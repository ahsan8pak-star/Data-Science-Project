#!/usr/bin/env python
"""
Check the compiled requirement manifests against the OSV advisory database.

Usage (from the repository root, with a pinned interpreter):

    .venv-win/Scripts/python.exe scripts/check_advisories.py \
        requirements/requirements.txt \
        requirements/requirements-win_dev.txt \
        requirements/requirements-wsl.txt

Every `name==version` pin in each manifest is sent to OSV's public batch API
(https://osv.dev). Each advisory returned is printed with the package,
version, advisory id, aliases, fixed versions when they exist and the
summary. Local version labels such as `+cpu` are stripped for the lookup,
because PyPI and OSV record versions without them.

CI runs this before installing anything: both the GitHub matrix and GitLab
audit all three compiled manifests (`requirements.txt`,
`requirements-win_dev.txt` and `requirements-wsl.txt`). A pin that matches a
known advisory exits 1.

Accepted risk lives in ALLOWED below. An entry names the package and the
advisory id, and an entry that matches no finding also exits 1, so an
accepted risk cannot quietly outlive the pinned version or the fixed release.
"""

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"
OSV_VULN_URL = "https://api.osv.dev/v1/vulns/"
OSV_BATCH_SIZE = 100
OSV_TIMEOUT_SECONDS = 30
PIN = re.compile(r"^([A-Za-z0-9_.-]+)(?:\[[^\]]*\])?==([^\s#]+)")

"""
Accepted risks keyed by (package, advisory id) -> why the risk is accepted.

Keep in step with the "Dependabot alert triage" section of
git_repo_progress/CI_CD_EVALUATION.md.
"""
ALLOWED = {
    ("pillow", "GHSA-rr9w-vmjp-9cg9"): (
        "accepted 24 December 2026: Pillow ImageMath division and modulo "
        "overflow, no patched version; the repository only writes QR PNGs and "
        "reopens them in one test"
    ),
}


def parse_pins(path):
    """Return the (name, version) pins in one compiled manifest, in file order."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise SystemExit(f"check_advisories: cannot read {path}: {error}") from None
    pins = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = PIN.match(line)
        if match is None:
            raise SystemExit(
                f"check_advisories: {path}:{number} is not a pinned "
                f"requirement: {line!r}"
            )
        pins.append((match.group(1), match.group(2)))
    return pins


def _request_json(url, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(
            request, timeout=OSV_TIMEOUT_SECONDS
        ) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError) as error:
        raise SystemExit(
            f"check_advisories: OSV request failed for {url}: {error}"
        ) from None


def query_advisories(pins, request_json):
    """
    Return ({(package, version): [advisory ids]}, {id: advisory detail}).

    `pins` is an iterable of (name, version). Duplicate pins are queried
    once. OSV's batch response carries only ids, so each id is fetched once
    from the vuln endpoint to get its aliases, summary and fixed versions.
    """
    unique = sorted(set(pins))
    hits = {}
    for start in range(0, len(unique), OSV_BATCH_SIZE):
        chunk = unique[start:start + OSV_BATCH_SIZE]
        payload = {
            "queries": [
                {
                    "package": {"name": name, "ecosystem": "PyPI"},
                    "version": version.split("+", 1)[0],
                }
                for name, version in chunk
            ]
        }
        response = request_json(OSV_BATCH_URL, payload)
        results = response.get("results") if isinstance(response, dict) else None
        if not isinstance(results, list) or len(results) != len(chunk):
            raise SystemExit(
                "check_advisories: OSV returned an unexpected batch response"
            )
        for key, result in zip(chunk, results, strict=True):
            vulns = result.get("vulns", []) if isinstance(result, dict) else None
            if not isinstance(vulns, list):
                raise SystemExit(
                    "check_advisories: OSV returned an unexpected batch entry"
                )
            ids = []
            for vuln in vulns:
                advisory_id = vuln.get("id") if isinstance(vuln, dict) else None
                if not isinstance(advisory_id, str) or not advisory_id:
                    raise SystemExit(
                        "check_advisories: OSV returned a vulnerability "
                        "without an id"
                    )
                ids.append(advisory_id)
            if ids:
                hits[key] = sorted(set(ids))
    details = {}
    for ids in hits.values():
        for advisory_id in ids:
            if advisory_id not in details:
                details[advisory_id] = request_json(OSV_VULN_URL + advisory_id)
    return hits, details


def _fixed_versions(vuln):
    fixed = set()
    affected = vuln.get("affected", [])
    if not isinstance(affected, list):
        return []
    for entry in affected:
        ranges = entry.get("ranges", []) if isinstance(entry, dict) else []
        for version_range in ranges:
            events = (
                version_range.get("events", [])
                if isinstance(version_range, dict)
                else []
            )
            for event in events:
                if isinstance(event, dict) and isinstance(event.get("fixed"), str):
                    fixed.add(event["fixed"])
    return sorted(fixed)


def audit(manifests, request_json, allowed):
    """
    Check `manifests` and return (lines, failed, pin_count, accepted_count).

    `manifests` is a list of (label, pins) pairs; `request_json` is the HTTP
    reader, injectable so the tests stay offline; `allowed` maps
    (package, advisory id) to the recorded reason for accepting the risk.
    """
    pins = [
        (name.lower(), version)
        for _, entries in manifests
        for name, version in entries
    ]
    hits, details = query_advisories(pins, request_json)
    used = set()
    lines = []
    failed = False
    accepted_count = 0
    for label, entries in manifests:
        for name, version in entries:
            for advisory_id in hits.get((name.lower(), version), []):
                vuln = details.get(advisory_id, {})
                if not isinstance(vuln, dict):
                    vuln = {}
                aliases = vuln.get("aliases", [])
                ids = {advisory_id}
                if isinstance(aliases, list):
                    ids.update(
                        alias for alias in aliases if isinstance(alias, str)
                    )
                matches = sorted(
                    key for key in ids if (name.lower(), key) in allowed
                )
                summary = (vuln.get("summary") or "").strip()
                fixed = _fixed_versions(vuln)
                fix_text = ", ".join(fixed) if fixed else "no fixed version yet"
                alias_text = ", ".join(sorted(ids - {advisory_id}))
                detail = f"{name}=={version} {advisory_id}"
                if alias_text:
                    detail += f" ({alias_text})"
                detail += f" [{fix_text}]: {summary}"
                if matches:
                    key = (name.lower(), matches[0])
                    used.add(key)
                    accepted_count += 1
                    lines.append(
                        f"ALLOWED {label}: {detail} -- {allowed[key]}"
                    )
                else:
                    failed = True
                    lines.append(f"VULNERABLE {label}: {detail}")
    for package, advisory_id in sorted(set(allowed) - used):
        failed = True
        lines.append(
            f"STALE IGNORE {package} {advisory_id}: no finding matched this "
            "entry; remove it from ALLOWED"
        )
    pin_count = sum(len(entries) for _, entries in manifests)
    return lines, failed, pin_count, accepted_count


def main(argv=None, request_json=None, allowed=None):
    """
    Audit each manifest argument; return 0 when clean and 1 on findings.

    `request_json` and `allowed` exist so tests can inject a fake OSV reader
    and a known allowlist. CI and local runs call main() with the defaults.
    """
    parser = argparse.ArgumentParser(
        description="Check compiled requirement manifests against OSV advisories."
    )
    parser.add_argument(
        "manifests",
        nargs="+",
        type=Path,
        help="compiled requirements files (one pinned name==version per line)",
    )
    args = parser.parse_args(argv)
    reader = _request_json if request_json is None else request_json
    accepted_risks = ALLOWED if allowed is None else allowed
    manifests = []
    for path in args.manifests:
        entries = parse_pins(path)
        if not entries:
            raise SystemExit(
                f"check_advisories: {path} has no pinned requirements"
            )
        manifests.append((path.name, entries))
    lines, failed, pin_count, accepted = audit(
        manifests, reader, accepted_risks
    )
    for line in lines:
        print(line)
    if failed:
        print(
            f"check_advisories: FAILED - {len(manifests)} manifest(s), "
            f"{pin_count} pins; see findings above"
        )
        return 1
    print(
        f"check_advisories: CLEAN - {len(manifests)} manifest(s), "
        f"{pin_count} pins, {accepted} accepted advisory finding(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

