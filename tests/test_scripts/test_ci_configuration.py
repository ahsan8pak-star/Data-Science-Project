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

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GITHUB_WORKFLOW = REPO_ROOT / ".github" / "workflows" / "tests.yml"
GITLAB_WORKFLOW = REPO_ROOT / ".gitlab-ci.yml"
PYPROJECT = REPO_ROOT / "pyproject.toml"
CI_EVALUATION = REPO_ROOT / "git_repo_progress" / "CI_CD_EVALUATION.md"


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

