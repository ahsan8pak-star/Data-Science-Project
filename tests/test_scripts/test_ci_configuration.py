"""
Guards for the GitHub Actions and GitLab CI test entry points.

[AI-authored fix]
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GITHUB_WORKFLOW = REPO_ROOT / ".github" / "workflows" / "tests.yml"
GITLAB_WORKFLOW = REPO_ROOT / ".gitlab-ci.yml"
PYPROJECT = REPO_ROOT / "pyproject.toml"
CI_EVALUATION = REPO_ROOT / "git_repo_progress" / "CI_CD_EVALUATION.md"


def test_both_ci_pipelines_run_the_report_runner_with_coverage():
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")

    assert "python scripts/test_report.py --cov" in github
    assert "python scripts/test_report.py --cov" in gitlab
    assert "coverage.xml" in github
    assert "coverage.xml" in gitlab


def test_both_ci_pipelines_upload_test_and_coverage_reports():
    github = GITHUB_WORKFLOW.read_text(encoding="utf-8")
    gitlab = GITLAB_WORKFLOW.read_text(encoding="utf-8")

    assert "test_report.md" in github
    assert "test_report.xml" in github
    assert "test_report.md" in gitlab
    assert "test_report.xml" in gitlab


def test_coverage_has_a_repository_fail_under_guard():
    pyproject = PYPROJECT.read_text(encoding="utf-8")

    assert "fail_under = 95" in pyproject


def test_ci_cd_evaluation_record_exists():
    evaluation = CI_EVALUATION.read_text(encoding="utf-8")

    assert "## Why CI/CD is relevant" in evaluation
    assert "## Main CI/CD tasks" in evaluation
    assert "## Evaluation criteria" in evaluation
    assert "## GitHub Copilot and OpenCode integration" in evaluation
    assert "## Worktree integration" in evaluation
    assert "## Free-tier model evaluation" in evaluation

