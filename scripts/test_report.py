"""
Test outcome reporter for the repository suite.

Runs the full pytest suite as a subprocess, then turns its exit code, its
JUnit XML and its ``-ra`` short summary into one report that names the
successes, the skips with their reasons, and the failures with the line
that failed. The point is to answer "what happened and why" once, instead
of re-running pytest by hand and reading the scroll-back: the GitHub and
GitLab pipelines call this same script, so a local run and a pipeline run
print the identical explanation.

Usage (the suite is anchored to the repository root, so any working
directory works):

    .venv-win/Scripts/python.exe scripts/test_report.py
    .venv-wsl/bin/python scripts/test_report.py
    python scripts/test_report.py -k ranking -q     # extra arguments are
                                                     # passed to pytest

Artefacts: ``test_report.md`` and ``test_report.xml`` are written into the
repository root and are gitignored, so a run never leaves untracked files
in the working tree (the repo-hygiene guard exists to keep exactly that
from happening).

Exit status: pytest's own exit code is propagated - 0 for a green suite,
1 for failures - so a pipeline can gate on this script directly. Three
codes above pytest's range are the runner's own: 6 means the run could not
start, 7 means it timed out, and 130 means it was interrupted by hand.
"""

import argparse
import datetime as dt
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = REPO_ROOT / "test_report.md"
DEFAULT_JUNIT = REPO_ROOT / "test_report.xml"
DEFAULT_TIMEOUT = 1800  # 30 minutes: past this the suite is hung, not slow

# pytest's documented exit codes, so the verdict line can say what the
# number means rather than leaving the reader to look it up.
EXIT_MEANINGS = {
    0: "all tests passed",
    1: "some tests failed",
    2: "the run was interrupted",
    3: "an internal error inside pytest itself",
    4: "pytest could not be started (bad usage or a missing dependency)",
    5: "no tests were collected - check testpaths in pyproject.toml",
}

# The runner's own codes, deliberately outside pytest's 0-5 range.
EXIT_RUNNER_PROBLEM = 6
EXIT_TIMED_OUT = 7
EXIT_INTERRUPTED = 130

TAIL_LINES = 40  # how much of pytest's own output a failing report keeps


def run_suite(pytest_args, timeout, junit_path, stages):
    """
    Run pytest as a subprocess and record what happened.

    Returns a dict with the return code (or None when the process never
    produced one), the captured output, the elapsed seconds and a problem
    description when the *runner* failed rather than the suite. Every
    branch appends one human sentence to ``stages`` - that list is the
    "what happened" section of the report.
    """
    cmd = [sys.executable, "-m", "pytest", f"--junitxml={junit_path}", *pytest_args]
    stages.append(
        "Interpreter: "
        f"{sys.executable} (Python {sys.version.split()[0]}), "
        f"working directory {REPO_ROOT}"
    )
    stages.append("Command: " + " ".join(cmd))

    started = time.monotonic()
    try:
        result = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        # The interpreter named in sys.executable has vanished - a venv
        # folder deleted underneath us, or a wrong path in the command.
        stages.append(
            "Run: FAILED before pytest started - the interpreter "
            f"{sys.executable} does not exist. Re-create or re-activate the "
            "pinned venv (.venv-win or .venv-wsl)."
        )
        return {
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "seconds": 0.0,
            "problem": "interpreter not found",
            "exit": EXIT_RUNNER_PROBLEM,
        }
    except PermissionError:
        # Windows: the venv's python.exe is blocked by policy or in use.
        stages.append(
            "Run: FAILED before pytest started - permission denied when "
            f"launching {sys.executable}. Close other processes using it, "
            "or re-create the venv."
        )
        return {
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "seconds": 0.0,
            "problem": "interpreter not executable",
            "exit": EXIT_RUNNER_PROBLEM,
        }
    except subprocess.TimeoutExpired as exc:
        # The suite hung. exc.stdout/stderr hold everything captured up to
        # the kill, and the last line printed is usually the test that hung.
        seconds = time.monotonic() - started
        tail = _tail(exc.stdout or "")
        stages.append(
            f"Run: TIMED OUT after {timeout:.0f}s and was killed. The last "
            f"thing pytest printed was: {tail[-1] if tail else '(nothing)'}"
        )
        return {
            "returncode": None,
            "stdout": _as_text(exc.stdout),
            "stderr": _as_text(exc.stderr),
            "seconds": seconds,
            "problem": f"timed out after {timeout}s",
            "exit": EXIT_TIMED_OUT,
        }
    except OSError as exc:
        # Catch-all for anything else the OS can refuse: missing shared
        # libraries, broken pipe, disk trouble.
        stages.append(f"Run: FAILED before pytest started - {exc!r}")
        return {
            "returncode": None,
            "stdout": "",
            "stderr": repr(exc),
            "seconds": 0.0,
            "problem": repr(exc),
            "exit": EXIT_RUNNER_PROBLEM,
        }

    seconds = time.monotonic() - started
    meaning = EXIT_MEANINGS.get(result.returncode, "unrecognised exit code")
    stages.append(
        f"Run: pytest exited {result.returncode} after {seconds:.1f}s - "
        f"{meaning}."
    )
    return {
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "seconds": seconds,
        "problem": None,
        "exit": result.returncode,
    }


def _as_text(value):
    """TimeoutExpired carries bytes even in text mode on some platforms."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    return value


def _tail(text, lines=TAIL_LINES):
    """The last ``lines`` non-empty lines of captured output."""
    rows = [row for row in text.splitlines() if row.strip()]
    return rows[-lines:]


def read_junit(junit_path, stdout, stages):
    """
    Parse the JUnit XML pytest wrote into counts and per-test rows.

    Returns ``(summary, problem)``. When the XML cannot be used at all the
    counts are recovered from pytest's own ``== N passed ==`` summary line
    instead, so a broken report file degrades to coarse numbers rather
    than to no report - the fallback is recorded in ``stages`` either way.
    """
    try:
        root = ET.parse(junit_path).getroot()
    except FileNotFoundError:
        stages.append(
            "Report: pytest never wrote the XML file, so the counts below "
            "come from its final summary line instead."
        )
        return _fallback_summary(stdout, stages), (
            "JUnit XML missing"
        )
    except ET.ParseError as exc:
        stages.append(
            f"Report: the XML file exists but is not valid XML ({exc}); "
            "falling back to pytest's final summary line."
        )
        return _fallback_summary(stdout, stages), f"invalid XML: {exc}"
    except OSError as exc:
        stages.append(f"Report: the XML file could not be read ({exc}).")
        return None, f"unreadable XML: {exc}"

    # pytest writes a bare <testsuite>; wrappers that emit <testsuites>
    # are handled by descending to the first testsuite element.
    suite = root if root.tag == "testsuite" else root.find(".//testsuite")
    if suite is None:
        stages.append("Report: the XML file contains no <testsuite> element.")
        return None, "no testsuite element"

    tests = int(suite.get("tests", 0))
    failures = int(suite.get("failures", 0))
    errors = int(suite.get("errors", 0))
    skipped = int(suite.get("skipped", 0))

    fail_rows, skip_rows = [], []
    for case in suite.iter("testcase"):
        identity = f"{case.get('classname', '')}::{case.get('name', '')}"
        failure = case.find("failure")
        error = case.find("error")
        skipped_el = case.find("skipped")
        if failure is not None or error is not None:
            element = failure if failure is not None else error
            detail = (element.get("message") or "").strip()
            body = (element.text or "").strip()
            fail_rows.append(
                {
                    "id": identity,
                    "kind": "error" if error is not None else "failure",
                    "detail": detail or body.splitlines()[0] if body else "(no message)",
                    "where": _locate(body) or "",
                }
            )
        elif skipped_el is not None:
            reason = (skipped_el.get("message") or "").strip()
            skip_rows.append({"id": identity, "reason": reason})

    """
    The -ra short summary carries the skip reason in a fuller form than
    the XML attribute for several marker styles, so it is used to fill
    the rows whose reason came back empty.
    """
    for row in skip_rows:
        if not row["reason"]:
            row["reason"] = _ra_reason_for(stdout, row["id"]) or "(no reason given)"

    summary = {
        "tests": tests,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "passed": max(tests - failures - errors - skipped, 0),
        "fail_rows": fail_rows,
        "skip_rows": skip_rows,
        "source": "JUnit XML",
    }
    stages.append(
        f"Report: parsed {tests} test cases from {Path(junit_path).name} "
        f"({summary['passed']} passed, {skipped} skipped, "
        f"{failures} failed, {errors} errors)."
    )
    return summary, None


def _fallback_summary(stdout, stages):
    """
    Recover the four counts from pytest's final ``== ... ==`` line when
    the XML file cannot be used. Only totals come back - there are no
    per-test rows, and the report says so.
    """
    counts = {"passed": 0, "skipped": 0, "failures": 0, "errors": 0}
    found = False
    for number, word in re.findall(r"(\d+) (passed|skipped|failed|error)", stdout):
        key = {"failed": "failures", "error": "errors"}.get(word, word)
        counts[key] += int(number)
        found = True
    if not found:
        stages.append(
            "Report: no summary line either - the counts below are zero "
            "because pytest produced no usable output."
        )
        return None
    return {
        "tests": counts["passed"] + counts["skipped"] + counts["failures"] + counts["errors"],
        "failures": counts["failures"],
        "errors": counts["errors"],
        "skipped": counts["skipped"],
        "passed": counts["passed"],
        "fail_rows": [
            {"id": line, "kind": "failure", "detail": "", "where": ""}
            for line in _ra_lines(stdout, "FAILED")
        ],
        "skip_rows": [
            {"id": line, "reason": ""} for line in _ra_lines(stdout, "SKIPPED")
        ],
        "source": "pytest summary line",
    }


def _ra_lines(stdout, prefix):
    """The ``FAILED ...`` / ``SKIPPED ...`` lines of the -ra short summary."""
    return [
        line.strip()
        for line in stdout.splitlines()
        if line.strip().startswith(prefix)
    ]


def _ra_reason_for(stdout, identity):
    """Look one skipped test's ``SKIPPED [n] file:line: reason`` line up."""
    needle = identity.split("::")[-1]
    for line in _ra_lines(stdout, "SKIPPED"):
        if needle and needle in line:
            return line.split(":", 2)[-1].strip()
    return ""


def _locate(traceback_text):
    """The last ``file.py:line`` the traceback mentions - where it broke."""
    matches = re.findall(r"([\w./\\-]+\.py):\d+", traceback_text)
    return matches[-1] if matches else ""


def render_markdown(run, summary, problem, stages, command_label):
    """Build the Markdown report: verdict, counts, skips, failures, story."""
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    verdict, explanation = _verdict(run, summary, problem)

    lines = [
        "# Test report",
        "",
        f"- When: {now}",
        f"- Interpreter: {sys.executable}",
        f"- Command: `{command_label}`",
        f"- Duration: {run['seconds']:.1f}s",
        "",
        "## Verdict",
        "",
        f"**{verdict}** - {explanation}",
        "",
        "## Results",
        "",
        "| Outcome | Count |",
        "| --- | ---: |",
    ]
    if summary:
        lines += [
            f"| Passed | {summary['passed']} |",
            f"| Skipped | {summary['skipped']} |",
            f"| Failed | {summary['failures']} |",
            f"| Errors | {summary['errors']} |",
            f"| **Total** | **{summary['tests']}** |",
            "",
            f"_Counts from: {summary['source']}._",
        ]
    else:
        lines += [
            "| Passed | unknown |",
            "| Skipped | unknown |",
            "| Failed | unknown |",
            "| Errors | unknown |",
            "| **Total** | **unknown** |",
            "",
            "_No usable test output - see What happened below._",
        ]

    if summary and summary["skip_rows"]:
        lines += ["", f"## Skips ({summary['skipped']})", "", "| Test | Reason |", "| --- | --- |"]
        for row in summary["skip_rows"]:
            lines.append(f"| {_cell(row['id'])} | {_cell(row['reason'])} |")
    elif summary:
        lines += ["", f"## Skips ({summary['skipped']})", "", "None."]

    if summary and summary["fail_rows"]:
        title = "Failures and errors" if summary["errors"] else "Failures"
        lines += ["", f"## {title} ({len(summary['fail_rows'])})", "", "| Test | What happened | Where |", "| --- | --- | --- |"]
        for row in summary["fail_rows"]:
            where = row["where"] or ""
            lines.append(f"| {_cell(row['id'])} | {_cell(row['detail'])} | {_cell(where)} |")
    elif summary:
        lines += ["", "## Failures", "", "None."]

    lines += ["", "## What happened", ""]
    for index, stage in enumerate(stages, 1):
        lines.append(f"{index}. {stage}")

    """
    A failing run keeps the tail of pytest's own output: in CI that is
    the difference between a red job that explains itself and one that
    needs a re-run with flags.
    """
    if run["stdout"] and run["returncode"] not in (0, None):
        lines += ["", "## pytest output (tail)", "", "```"]
        lines += _tail(run["stdout"])
        lines += ["```"]
    if run["stderr"]:
        lines += ["", "## pytest stderr (tail)", "", "```"]
        lines += _tail(run["stderr"])
        lines += ["```"]

    return "\n".join(lines) + "\n"


def _verdict(run, summary, problem):
    """One bold word and one sentence: the report's headline."""
    if run["returncode"] is None:
        meaning = {
            EXIT_TIMED_OUT: "the suite hung and was killed",
            EXIT_RUNNER_PROBLEM: "the runner could not start pytest",
        }.get(run["exit"], "the run did not complete")
        return "NOT RUN", f"{meaning} ({run['problem']})."
    if run["returncode"] == 0 and summary:
        return "PASSED", (
            f"{summary['passed']} passed, {summary['skipped']} skipped - "
            "pytest exit code 0."
        )
    if run["returncode"] == 0:
        return "PASSED", "pytest exited 0, though the counts could not be read."
    if summary and (summary["failures"] or summary["errors"]):
        return "FAILED", (
            f"{summary['failures']} failed, {summary['errors']} errored, "
            f"{summary['passed']} passed - pytest exit code "
            f"{run['returncode']}: {EXIT_MEANINGS.get(run['returncode'], '?')}."
        )
    if problem:
        return "FAILED", (
            f"pytest exited {run['returncode']} and the report could not be "
            f"read ({problem})."
        )
    return "FAILED", (
        f"pytest exit code {run['returncode']}: "
        f"{EXIT_MEANINGS.get(run['returncode'], 'unknown')}."
    )


def _cell(text):
    """Escape the pipes so a test id cannot break the Markdown table."""
    return str(text).replace("|", "\\|").replace("\n", " ")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run the pytest suite and write a verdict report.",
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--junit", type=Path, default=DEFAULT_JUNIT)
    args, pytest_args = parser.parse_known_args(argv)

    stages = []
    try:
        run = run_suite(pytest_args, args.timeout, args.junit, stages)
        summary, problem = read_junit(args.junit, run["stdout"], stages)
        command_label = " ".join(["pytest", *pytest_args]) or "pytest (default testpaths)"
        markdown = render_markdown(run, summary, problem, stages, command_label)

        try:
            args.report.write_text(markdown, encoding="utf-8", newline="\n")
            stages.append(f"Written: {args.report}")
        except OSError as exc:
            # The report itself could not be written - say so on stdout,
            # where a pipeline still captures it, rather than losing it.
            print(f"warning: could not write {args.report}: {exc}", file=sys.stderr)

        print(markdown)
        return run["exit"]
    except KeyboardInterrupt:
        # Ctrl-C mid-suite: pytest dies with 2, but the reader deserves a
        # sentence saying the run was stopped by hand rather than "failed".
        print(
            "\nInterrupted by hand - the suite was stopped before it "
            "finished, so the counts above are partial.",
            file=sys.stderr,
        )
        return EXIT_INTERRUPTED


if __name__ == "__main__":
    sys.exit(main())

