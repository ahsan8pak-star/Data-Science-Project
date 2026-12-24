"""
Offline tests for scripts/check_advisories.py, the OSV advisory check CI runs
on requirements.txt, requirements-win_dev.txt and requirements-wsl.txt before
installing anything.

Every test injects a fake request_json reader, so the suite never touches
the network. The fake records the queries it receives, which is how the
local-version test proves `2.14.1+cpu` is looked up as `2.14.1`.
"""

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_advisories as ca


def _reader(hits, details, requests=None):
    """
    Build a fake request_json for OSV.

    `hits` maps (package, version as sent to OSV) to [advisory ids];
    `details` maps advisory id to the detail payload returned by the vuln
    endpoint. When `requests` is given, every (url, payload) is appended.
    """
    def request_json(url, payload=None):
        if requests is not None:
            requests.append((url, payload))
        if url == ca.OSV_BATCH_URL:
            results = []
            for query in payload["queries"]:
                key = (query["package"]["name"], query["version"])
                ids = hits.get(key, [])
                results.append(
                    {"vulns": [{"id": advisory_id} for advisory_id in ids]}
                    if ids
                    else {}
                )
            return {"results": results}
        if url.startswith(ca.OSV_VULN_URL):
            return details[url[len(ca.OSV_VULN_URL):]]
        raise AssertionError(f"unexpected URL {url}")

    return request_json


def test_parse_pins_reads_pins_and_skips_comments(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text(
        "# header\n\ncoverage[toml]==7.18.0    # via requirements.in\n"
        "torch==2.14.1+cpu    # via requirements-wsl.in\n",
        encoding="utf-8",
    )
    assert ca.parse_pins(manifest) == [
        ("coverage", "7.18.0"),
        ("torch", "2.14.1+cpu"),
    ]


def test_parse_pins_rejects_an_unpinned_line(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("requests\n", encoding="utf-8")
    with pytest.raises(SystemExit) as excinfo:
        ca.parse_pins(manifest)
    message = str(excinfo.value)
    assert "not a pinned requirement" in message
    assert "requests" in message


def test_real_manifests_parse_with_the_pins_ci_audits():
    windows = dict(ca.parse_pins(REPO_ROOT / "requirements" / "requirements.txt"))
    dev = dict(
        ca.parse_pins(REPO_ROOT / "requirements" / "requirements-win_dev.txt")
    )
    wsl = dict(ca.parse_pins(REPO_ROOT / "requirements" / "requirements-wsl.txt"))
    assert windows["pillow"] == "13.0.0"
    assert {"ruff", "mypy", "jupyter"} <= set(dev)
    assert wsl["pillow"] == "13.0.0"
    assert wsl["torch"].endswith("+cpu")


def test_clean_manifests_return_zero(tmp_path, capsys):
    manifests = []
    for name, pin in (
        ("requirements.txt", "requests==2.34.2"),
        ("requirements-win_dev.txt", "ruff==0.17.6"),
        ("requirements-wsl.txt", "torch==2.14.1+cpu"),
    ):
        manifest = tmp_path / name
        manifest.write_text(pin + "\n", encoding="utf-8")
        manifests.append(str(manifest))
    code = ca.main(manifests, request_json=_reader({}, {}), allowed={})
    assert code == 0
    assert (
        "check_advisories: CLEAN - 3 manifest(s), 3 pins, 0 accepted "
        "advisory finding(s)" in capsys.readouterr().out
    )


def test_advisory_outside_the_allowlist_fails_and_names_the_details(tmp_path, capsys):
    advisory_id = "GHSA-aaaa-bbbb-cccc"
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("requests==2.34.2\n", encoding="utf-8")
    hits = {("requests", "2.34.2"): [advisory_id]}
    details = {
        advisory_id: {
            "id": advisory_id,
            "aliases": ["CVE-2026-0001"],
            "summary": "Example library overflow",
            "affected": [
                {"ranges": [{"events": [{"introduced": "0"}, {"fixed": "2.0.0"}]}]}
            ],
        }
    }
    code = ca.main([str(manifest)], request_json=_reader(hits, details), allowed={})
    assert code == 1
    out = capsys.readouterr().out
    assert (
        "VULNERABLE requirements.txt: requests==2.34.2 GHSA-aaaa-bbbb-cccc "
        "(CVE-2026-0001) [2.0.0]: Example library overflow" in out
    )
    assert "check_advisories: FAILED - 1 manifest(s), 1 pins" in out


def test_allowlisted_pillow_advisory_passes_with_a_note(tmp_path, capsys):
    advisory_id = "GHSA-rr9w-vmjp-9cg9"
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("pillow==13.0.0\n", encoding="utf-8")
    hits = {("pillow", "13.0.0"): [advisory_id]}
    details = {
        advisory_id: {
            "id": advisory_id,
            "aliases": ["CVE-2026-137940"],
            "summary": "Pillow: ImageMath integer division and modulo can "
            "trigger a hardware exception",
            "affected": [
                {
                    "ranges": [
                        {"events": [{"introduced": "0"}, {"last_affected": "13.0.0"}]}
                    ]
                }
            ],
        }
    }
    code = ca.main(
        [str(manifest)], request_json=_reader(hits, details), allowed=ca.ALLOWED
    )
    assert code == 0
    out = capsys.readouterr().out
    assert (
        "ALLOWED requirements.txt: pillow==13.0.0 GHSA-rr9w-vmjp-9cg9 "
        "(CVE-2026-137940) [no fixed version yet]:" in out
    )
    assert "CLEAN - 1 manifest(s), 1 pins, 1 accepted advisory finding(s)" in out


def test_unused_allowlist_entry_fails(tmp_path, capsys):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("requests==2.34.2\n", encoding="utf-8")
    code = ca.main([str(manifest)], request_json=_reader({}, {}), allowed=ca.ALLOWED)
    assert code == 1
    out = capsys.readouterr().out
    assert "STALE IGNORE pillow GHSA-rr9w-vmjp-9cg9" in out
    assert "remove it from ALLOWED" in out


def test_local_version_label_is_stripped_for_the_lookup(tmp_path, capsys):
    advisory_id = "GHSA-1111-2222-3333"
    manifest = tmp_path / "requirements-wsl.txt"
    manifest.write_text("torch==2.14.1+cpu\n", encoding="utf-8")
    requests = []
    hits = {("torch", "2.14.1"): [advisory_id]}
    details = {
        advisory_id: {
            "id": advisory_id,
            "aliases": [],
            "summary": "torch lookup proof",
            "affected": [{"ranges": [{"events": [{"fixed": "2.16.0"}]}]}],
        }
    }
    code = ca.main(
        [str(manifest)],
        request_json=_reader(hits, details, requests),
        allowed={},
    )
    assert code == 1
    assert requests[0][1]["queries"] == [
        {"package": {"name": "torch", "ecosystem": "PyPI"}, "version": "2.14.1"}
    ]
    assert (
        "torch==2.14.1+cpu GHSA-1111-2222-3333 [2.16.0]: torch lookup proof"
        in capsys.readouterr().out
    )


def test_malformed_osv_response_aborts(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("requests==2.34.2\n", encoding="utf-8")

    def bad_reader(url, payload=None):
        return {"results": []}

    with pytest.raises(SystemExit) as excinfo:
        ca.main([str(manifest)], request_json=bad_reader, allowed={})
    assert "unexpected batch response" in str(excinfo.value)


def test_the_only_allowed_advisory_is_the_no_fix_pillow_one():
    assert set(ca.ALLOWED) == {("pillow", "GHSA-rr9w-vmjp-9cg9")}
    assert "no patched version" in ca.ALLOWED[("pillow", "GHSA-rr9w-vmjp-9cg9")]

