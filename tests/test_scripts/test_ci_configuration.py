"""
Guards for the GitHub Actions and GitLab CI test entry points.

Both pipelines are meant to be the *same* test run seen from two places:
`.github/workflows/tests.yml` runs two OS legs and `.gitlab-ci.yml` runs
one, but all three call `scripts/test_report.py` with coverage, so the
verdict, the skip reasons and the failing line read identically whether
they came from a pipeline or from a local run.

These guards read the workflow files as text and assert that contract
holds. The failure they exist to catch is silent: a pipeline that drops
`--cov`, or stops uploading the report, still goes green while telling
you less and less about what it ran. Nothing here checks that the suite
passes - that is the suite's own job. What is checked is that CI keeps
*reporting* the suite in the form the rest of the repository reads.

They are deliberately plain string checks rather than a YAML parse. The
claim being made is "this literal command appears in this file", which a
parse would have to reassemble afterwards, and a string test fails on the
edit that removed the line instead of on unrelated schema drift.

[AI-authored fix, Dec 2026] This module's docstring was the placeholder
`[AI-authored fix]` and its four tests carried neither docstrings nor
assertion messages, so a failure printed `assert 'x' in y` and left the
reader to work out which pipeline had lost what.
"""

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
GITHUB_WORKFLOW = REPO_ROOT / ".github" / "workflows" / "tests.yml"
GITLAB_WORKFLOW = REPO_ROOT / ".gitlab-ci.yml"
PYPROJECT = REPO_ROOT / "pyproject.toml"
CI_EVALUATION = REPO_ROOT / "git_repo_progress" / "CI_CD_EVALUATION.md"
AGENTS_DOC = REPO_ROOT / "agentic_models" / "AGENTS.md"
ROOT_AGENTS = REPO_ROOT / "AGENTS.md"
PROGRESSION = REPO_ROOT / "git_repo_progress" / "PROGRESSION.md"
FILE_RANKING = REPO_ROOT / "rank_file_scores" / "FILE_RANKING_GUIDE.md"


def _documented_python_minors():
    """The minor versions AGENTS.md names for the two pinned venvs."""
    text = AGENTS_DOC.read_text(encoding="utf-8")
    windows = re.search(
        r"`\.venv-win/Scripts/python\.exe` \((3\.\d+)\.\d+\)", text
    )
    linux = re.search(r"`\.venv-wsl/bin/python` \((3\.\d+)\.\d+\)", text)
    assert windows and linux, (
        "agentic_models/AGENTS.md no longer names the two pinned interpreter "
        "versions in its platform table"
    )
    return windows.group(1), linux.group(1)


def _standing_expected_output():
    """
    The newest "**Expected output of a green run.**" paragraph, flattened.

    The record keeps every dated section's own snapshot - 1609 collected,
    1607 passed, 1616 parsed - and those are history that must not be
    touched. The claim about *now* is the last such paragraph in the file,
    so the last marker wins: taking the first would read the 24 December
    snapshot as the current expectation.

    The paragraph is then cut at the next dated observation or section
    heading, because those repeat numbers belonging to the run they
    describe rather than to the standing claim.
    """
    text = CI_EVALUATION.read_text(encoding="utf-8")
    marker = "**Expected output of a green run.**"
    assert marker in text, (
        "CI_CD_EVALUATION.md states no expected output for a green run; "
        "that paragraph is what the count guards are compared against, "
        "so losing it loses the claim entirely"
    )
    standing = text.rsplit(marker, 1)[1]
    cuts = [standing.find(s) for s in ("**Observed run", "\n## ")]
    cuts = [c for c in cuts if c != -1]
    if cuts:
        standing = standing[: min(cuts)]
    return " ".join(standing.split())


def _expected_figures():
    """Parse the standing paragraph into every number it claims."""
    standing = _standing_expected_output()
    collected = re.search(r"The suite has (\d+) collected cases", standing)
    windows = re.search(r"Windows reports \*\*(\d+) passed\*\*", standing)
    wsl = re.search(
        r"WSL reports \*\*(\d+) passed, (\d+) skipped\*\*", standing
    )
    ci = re.search(
        r"expected to report \*\*(\d+) passed, (\d+) skipped, "
        r"(\d+) failed, (\d+) errors\*\* \((\d+) parsed",
        standing,
    )
    skips = re.search(r"the (\d+) skips are", standing)
    hits = {
        "collected total": collected,
        "Windows line": windows,
        "WSL line": wsl,
        "CI line": ci,
        "skip count": skips,
    }
    missing = [name for name, hit in hits.items() if hit is None]
    assert missing == [], (
        "the standing expected-output paragraph no longer states "
        + ", ".join(missing)
        + "; these guards read the figures rather than trusting them, so "
        "an unparseable claim has to fail loudly"
    )
    figures = {
        "collected": int(collected.group(1)),
        "windows_passed": int(windows.group(1)),
        "wsl_passed": int(wsl.group(1)),
        "wsl_skipped": int(wsl.group(2)),
        "ci_passed": int(ci.group(1)),
        "ci_skipped": int(ci.group(2)),
        "ci_failed": int(ci.group(3)),
        "ci_errors": int(ci.group(4)),
        "junit": int(ci.group(5)),
        "stated_skips": int(skips.group(1)),
    }
    # The breakdown sentence ends where the advisory line begins; the
    # period inside `aim.py` stops a plain sentence regex short.
    start = standing.index("skips are")
    tail = standing[start:]
    boundary = re.search(r"\badvisory\b", tail, re.IGNORECASE)
    if boundary:
        tail = tail[: boundary.start()]
    figures["breakdown"] = [int(n) for n in re.findall(r"\((\d+)\)", tail)]
    return figures


def _collected_every_tests_folder(request):
    """
    True when this session collected every tests/ subdirectory.

    Mirrors `_is_full_run` in `test_repo_doc_numbers.py`: a suite-size
    claim can only be checked against a whole-suite collection, because a
    targeted run of one folder collects a fraction of it. Kept local so
    this file stays a standalone reader of the CI documents, which is the
    shape every other guard in it has.
    """
    areas = {
        p.name
        for p in (REPO_ROOT / "tests").iterdir()
        if p.is_dir() and not p.name.startswith(("__", "."))
    }
    found = set()
    for item in request.session.items:
        node = getattr(item, "path", None) or getattr(item, "fspath", None)
        if node is None:
            continue
        parts = Path(str(node)).parts
        if "tests" in parts:
            index = parts.index("tests")
            if index + 1 < len(parts):
                found.add(parts[index + 1])
    return areas <= found


def test_both_ci_pipelines_run_the_report_runner_with_coverage():
    """
    Both pipelines must enter through the shared runner, with coverage on.

    `scripts/test_report.py` is what turns pytest's exit code and its JUnit
    XML into the report that the job summary and the artefacts carry, so a
    pipeline calling pytest directly would still go green while publishing
    none of that. `--cov` is asserted for a second reason: the repository's
    95% floor is measured by this invocation, and a pipeline that dropped
    it would report a green build with no coverage number attached.

    `coverage.xml` is asserted separately because it is the file the report
    step and the coverage upload both read - losing it breaks the
    pipeline's own reporting rather than the test run, which is a different
    fix and deserves to fail as a different line.
    """
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")

    assert "python scripts/test_report.py --cov" in github, (
        ".github/workflows/tests.yml no longer calls scripts/test_report.py "
        "with --cov; both pipelines must enter through the shared report "
        "runner, or a local run and a CI run will print different verdicts"
    )
    assert "python scripts/test_report.py --cov" in gitlab, (
        ".gitlab-ci.yml no longer calls scripts/test_report.py with --cov; "
        "the GitLab leg has to run the same entry point as GitHub or the "
        "two pipelines stop being comparable"
    )
    assert "coverage.xml" in github, (
        ".github/workflows/tests.yml no longer produces coverage.xml; the "
        "report and artefact steps both read that file"
    )
    assert "coverage.xml" in gitlab, (
        ".gitlab-ci.yml no longer produces coverage.xml; it is declared in "
        "artifacts.paths and read by the report step"
    )


def test_both_ci_pipelines_upload_test_and_coverage_reports():
    """
    The Markdown and JUnit reports must survive either pipeline.

    `test_report.md` is what gets appended to the GitHub job summary and
    published as a GitLab artefact; `test_report.xml` feeds GitLab's test
    widget. Both are written under `if: always()` / `when: always`, so they
    exist on a red run too - and that is the case that matters. A report
    that only appears when the suite passed cannot explain the run that
    failed, which is the one run somebody opens the log for.

    Each file is asserted per pipeline rather than once across both: the
    two pipelines declare their artefacts independently, so either one can
    lose a line the other still has, and a combined check would name
    neither.
    """
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")

    assert "test_report.md" in github, (
        "the GitHub workflow no longer publishes test_report.md; without "
        "it the job summary has no verdict, skip reasons or failing line"
    )
    assert "test_report.xml" in github, (
        "the GitHub workflow no longer uploads test_report.xml; the "
        "artefact is what a failed run is read from after the fact"
    )
    assert "test_report.md" in gitlab, (
        "the GitLab pipeline no longer publishes test_report.md as an "
        "artefact, so a run leaves nothing readable behind it"
    )
    assert "test_report.xml" in gitlab, (
        "the GitLab pipeline no longer declares test_report.xml under "
        "artifacts.reports.junit, so GitLab's test widget goes empty"
    )


def test_coverage_has_a_repository_fail_under_guard():
    """
    The 95% floor must live in configuration, not in a workflow step.

    `fail_under = 95` in pyproject.toml is read by pytest-cov on every run,
    local and CI alike, so the floor holds for somebody who never opens a
    pipeline. Pinning it inside the workflow instead would leave local runs
    unguarded, and leaving it nowhere would turn the 95% quoted in the
    documentation from a threshold into a claim.

    The assertion matches the literal the report prints, so it fails on the
    edit that lowers the floor rather than quietly accepting a smaller
    number - a guard that reports success after the standard moved would
    be worse than none.
    """
    pyproject = PYPROJECT.read_text(encoding="utf-8")

    assert "fail_under = 95" in pyproject, (
        "pyproject.toml no longer declares fail_under = 95; that floor is "
        "what makes the documented 95% a threshold instead of a claim, and "
        "without it local runs are not held to it at all"
    )


def test_ci_cd_evaluation_record_exists():
    """
    The CI/CD evaluation write-up must still answer all six questions.

    `CI_CD_EVALUATION.md` is the standing record of why this pipeline
    exists and how it was judged. Its headings are what make it checkable
    rather than prose: a rewrite that drops one has lost an answer the
    document exists to give, and nothing else in the repository would
    notice, because no other guard reads that file.

    Checked as headings rather than as a file-exists test, because the
    file existing is not the claim - the claim is that each question has
    been addressed. Every missing heading is reported at once, so one run
    names the whole gap instead of one heading per failure.
    """
    evaluation = CI_EVALUATION.read_text(encoding="utf-8")

    required = (
        "## Why CI/CD is relevant",
        "## Main CI/CD tasks",
        "## Evaluation criteria",
        "## GitHub Copilot and OpenCode integration",
        "## Worktree integration",
        "## Free-tier model evaluation",
    )
    missing = [heading for heading in required if heading not in evaluation]

    assert missing == [], (
        "CI_CD_EVALUATION.md is missing required section(s): "
        + ", ".join(missing)
        + "; the write-up must still answer every one of these questions"
    )


def test_the_standing_collected_figure_agrees_with_the_suite_docs():
    """
    The expected-output paragraph and the other suite figures agree.

    CI_CD_EVALUATION.md was the one place a suite count could go stale
    without failing anything: the doc-number guards pin AGENTS.md,
    PROGRESSION.md and FILE_RANKING_GUIDE.md to the live collection, but
    nothing read the expected-output paragraph, so it could keep saying
    one number while every other document moved on. Tying it to the
    documents those guards already check closes the gap in both
    directions, and on a full run the chain reaches the live count too:
    this test pins the paragraph to AGENTS.md, and
    `test_agents_passing_count_matches_the_session` pins AGENTS.md to
    what pytest actually collected.
    """
    collected = _expected_figures()["collected"]
    claims = {
        "AGENTS.md": re.findall(
            r"\((\d{3,4}) passed\)",
            ROOT_AGENTS.read_text(encoding="utf-8"),
        ),
        "agentic_models/AGENTS.md": re.findall(
            r"(\d{3,4}) passing tests",
            AGENTS_DOC.read_text(encoding="utf-8"),
        ),
        "PROGRESSION.md": re.findall(
            r"(\d{3,4}) (?:tests|passing)",
            PROGRESSION.read_text(encoding="utf-8"),
        ),
        "FILE_RANKING_GUIDE.md": re.findall(
            r"(\d{3,4}) passed",
            FILE_RANKING.read_text(encoding="utf-8"),
        ),
    }
    stale = {
        name: values
        for name, values in claims.items()
        if not values or any(int(v) != collected for v in values)
    }
    assert stale == {}, (
        f"CI_CD_EVALUATION.md claims {collected} collected, but these "
        f"documents disagree: {stale}; one of them is stale and no other "
        "guard can see which"
    )


def test_the_ci_split_sums_to_the_collected_total():
    """
    The green-run figures must add up in both directions.

    passed + skipped is what CI prints, the JUnit total is what the
    report parsed, and the two local lines are the same collection
    without the clone's skips. Any one of them drifting alone means a
    document was half-updated, which is precisely the state a reader
    trusting the paragraph would act on.
    """
    figures = _expected_figures()
    problems = []
    if figures["windows_passed"] != figures["collected"]:
        problems.append(
            f"Windows says {figures['windows_passed']} passed, collected "
            f"{figures['collected']}"
        )
    if figures["wsl_passed"] != figures["collected"]:
        problems.append(
            f"WSL says {figures['wsl_passed']} passed, collected "
            f"{figures['collected']}"
        )
    if figures["wsl_skipped"] != 0:
        problems.append(
            f"the local WSL line claims {figures['wsl_skipped']} skipped; "
            "only the CI clone is documented as skipping"
        )
    if figures["ci_passed"] + figures["ci_skipped"] != figures["collected"]:
        problems.append(
            f"CI splits {figures['ci_passed']} + {figures['ci_skipped']} "
            f"!= {figures['collected']}"
        )
    if figures["junit"] != figures["collected"]:
        problems.append(
            f"the JUnit report parsed {figures['junit']}, collected "
            f"{figures['collected']}"
        )
    if figures["ci_failed"] or figures["ci_errors"]:
        problems.append(
            f"a green run must report 0 failed and 0 errors, the "
            f"paragraph says {figures['ci_failed']} and "
            f"{figures['ci_errors']}"
        )
    assert problems == [], (
        "the standing expected-output figures do not reconcile: "
        + "; ".join(problems)
    )


def test_the_skip_breakdown_adds_up():
    """
    The nine skips are enumerated; the enumeration must equal the count.

    aim.py (1), the missing `backup` remote (1) and the SSH-only mirror
    and Backup comparisons (7) are why CI reports 9 skipped rather than
    0. If the count grows without the breakdown - or the other way
    round - the paragraph contradicts itself and a reader cannot tell
    which environment the extra skip belongs to.
    """
    figures = _expected_figures()
    assert figures["breakdown"], (
        "the standing paragraph names a skip count but enumerates no "
        "skips; the breakdown is what makes the count checkable"
    )
    assert sum(figures["breakdown"]) == figures["stated_skips"], (
        f"the breakdown {figures['breakdown']} sums to "
        f"{sum(figures['breakdown'])}, but the paragraph says "
        f"{figures['stated_skips']} skips"
    )
    assert figures["stated_skips"] == figures["ci_skipped"], (
        f"the breakdown describes {figures['stated_skips']} skips while "
        f"the CI line reports {figures['ci_skipped']}"
    )


def test_the_standing_collected_figure_matches_the_live_suite(request):
    """
    The paragraph's collected total is what pytest actually collects.

    The offline test above ties the paragraph to AGENTS.md; this makes
    the same claim directly, so a stale expected output fails with this
    document's own name instead of a message about a different file.
    Skipped on a targeted run, where one folder collects a fraction of
    the suite and the comparison would be meaningless.
    """
    collected = _expected_figures()["collected"]
    if not _collected_every_tests_folder(request):
        pytest.skip("suite-wide count only meaningful on a full-suite run")
    actual = len(request.session.items)
    assert collected == actual, (
        f"CI_CD_EVALUATION.md expects {collected} collected cases but "
        f"this run collected {actual}; the expected output is stale"
    )


def test_both_ci_pipelines_audit_the_pinned_manifests_before_install():
    """
    A known-vulnerable pin in any compiled manifest must fail CI.

    scripts/check_advisories.py checks the pins against OSV. Both pipelines
    audit all three compiled manifests (requirements.txt,
    requirements-win_dev.txt and requirements-wsl.txt) before the pip install
    step, so a bad pin fails before it reaches the runner. Dropping a manifest
    from the call, removing a call or moving it after install reopens the gap
    this guard exists to close.
    """
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")
    audit = (
        "python scripts/check_advisories.py "
        "requirements/requirements.txt "
        "requirements/requirements-win_dev.txt "
        "requirements/requirements-wsl.txt"
    )

    assert audit in github, (
        ".github/workflows/tests.yml no longer runs scripts/check_advisories.py "
        "on all three compiled manifests, so a vulnerable pin in a dropped "
        "manifest would go unchecked"
    )
    assert audit in gitlab, (
        ".gitlab-ci.yml no longer runs scripts/check_advisories.py on all "
        "three compiled manifests, so a vulnerable pin in a dropped manifest "
        "would go unchecked"
    )
    for mapping in (
        "requirements: requirements/requirements.txt",
        "requirements: requirements/requirements-wsl.txt",
    ):
        assert mapping in github, (
            ".github/workflows/tests.yml matrix no longer maps a leg to its "
            "install manifest; requirements.txt and requirements-wsl.txt must "
            "stay installed as before"
        )
    assert github.index(audit) < github.index("python -m pip install"), (
        "the advisory audit in .github/workflows/tests.yml must stay before "
        "pip install so a vulnerable pin fails before it is installed"
    )
    assert gitlab.index(audit) < gitlab.index("python -m pip install"), (
        "the advisory audit in .gitlab-ci.yml must stay before pip install so "
        "a vulnerable pin fails before it is installed"
    )


def test_ci_python_versions_match_the_pinned_interpreters():
    """
    Each CI leg must run the interpreter version that its venv pins.

    The two venvs are Python 3.14 on Windows and Python 3.12 on WSL/Linux,
    and agentic_models/AGENTS.md is where those versions are documented. A CI
    leg that silently moved to another minor would test a different runtime
    from the one the owner runs; pyproject.toml holds the floor and the
    Black targets for the same two versions so local formatting cannot drift
    to syntax only one leg can parse.
    """
    windows, linux = _documented_python_minors()
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")
    pyproject = PYPROJECT.read_text(encoding="utf-8")

    assert f'python: "{windows}"' in github, (
        f".github/workflows/tests.yml no longer runs Python {windows}, "
        "the Windows venv minor from agentic_models/AGENTS.md"
    )
    assert f'python: "{linux}"' in github, (
        f".github/workflows/tests.yml no longer runs Python {linux}, "
        "the WSL/Linux venv minor from agentic_models/AGENTS.md"
    )
    assert f"image: python:{linux}" in gitlab, (
        f".gitlab-ci.yml no longer uses the python:{linux} image matched to "
        "the WSL/Linux venv"
    )
    assert f'requires-python = ">={linux}"' in pyproject, (
        f"pyproject.toml no longer declares the >= {linux} interpreter floor "
        "that both CI legs satisfy"
    )
    for minor in (windows, linux):
        tag = f"py{minor.replace('.', '')}"
        assert f'"{tag}"' in pyproject, (
            "pyproject.toml [tool.black] target-version no longer includes "
            f"{tag}; Black must keep formatting parseable on both venv minors"
        )


def test_the_linux_ci_legs_share_the_same_environment_and_cache_rule():
    """
    GitHub's Ubuntu leg and GitLab must install the same pins the same way.

    Both are the .venv-wsl arm: Python 3.12, requirements-wsl.txt and the
    PyTorch CPU index. The pip caches must also follow the manifest, not a
    fixed key: a cache that survives a pin change can hide a fresh-install
    failure from every run after the first, which is the opposite of what a
    CI test is for.
    """
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")
    torch_index = "--extra-index-url=https://download.pytorch.org/whl/cpu"

    for name, text in (("GitHub", github), ("GitLab", gitlab)):
        assert "requirements/requirements-wsl.txt" in text, (
            f"{name} no longer installs requirements/requirements-wsl.txt as "
            "the Linux manifest; the two Linux legs would test different pins"
        )
        assert torch_index in text, (
            f"{name} no longer passes the PyTorch CPU index that the "
            "torch==...+cpu pin in requirements-wsl.txt needs"
        )

    assert "cache-dependency-path: ${{ matrix.requirements }}" in github, (
        "the GitHub pip cache no longer keys on the matrix manifest, so a "
        "changed requirements file could reuse wheels from older pins"
    )
    cache_block = gitlab.split("  cache:", 1)[1].split("  before_script:", 1)[0]
    assert "files:" in cache_block, (
        ".gitlab-ci.yml no longer hashes files into its cache key; a fixed "
        "key keeps stale wheels after a pin change"
    )
    assert "requirements/requirements-wsl.txt" in cache_block, (
        ".gitlab-ci.yml no longer keys its pip cache on "
        "requirements/requirements-wsl.txt"
    )
    assert "prefix: pip-wsl" in cache_block, (
        ".gitlab-ci.yml pip cache lost its pip-wsl prefix, so it could share "
        "a cache key with another environment"
    )


def test_github_actions_use_node24_majors():
    """
    The workflow must not fall back to action majors that run on Node 20.

    GitHub removed Node 20 from hosted runners on 23 September 2026, so the
    old tags warn on every run. The three actions this workflow uses must
    stay on a Node 24 major; the stale tags below are the exact ones this
    repository carried.
    """
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")

    for action in (
        "actions/checkout@v",
        "actions/setup-python@v",
        "actions/upload-artifact@v",
    ):
        assert action in github, (
            f".github/workflows/tests.yml no longer uses {action[:-1]}; the "
            "workflow must still check out, set up Python and upload reports"
        )
    for stale in (
        "actions/checkout@v4",
        "actions/setup-python@v5",
        "actions/upload-artifact@v4",
    ):
        assert stale not in github, (
            f".github/workflows/tests.yml is back on {stale}, an old major "
            "that hosted runners warn about"
        )

