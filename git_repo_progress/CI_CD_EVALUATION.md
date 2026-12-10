# CI/CD Evaluation and Maintenance Record

**Repository:** <https://github.com/ahsan8pak-star/Data-Science-Project>

**Recorded:** 9 December 2026

This record explains why CI/CD work is relevant to this repository, how the
main automation tasks are evaluated, and how GitHub Copilot and OpenCode fit
into the development workflow. It complements `AGENTS.md`, `NOTES.md`,
`PROGRESSION.md`, `DEPENDENCIES.md` and the December session log.

## Why CI/CD is relevant

The repository is a mixed portfolio containing learning scripts, applied
projects, tests, dependency manifests and documentation guards. A local test
run alone cannot prove that Windows and Linux reproductions work in the same
way. CI/CD is therefore relevant for three reasons:

1. It runs the test suite without relying on a developer's active shell.
2. It verifies cross-platform behaviour on Windows and Ubuntu runners.
3. It turns coverage, JUnit and dependency drift into retained evidence.

## Main CI/CD tasks

| Task | Relevance | Main evidence |
| --- | --- | --- |
| Restore clone-only directories | The clone must recreate ignored or empty paths before repository guards run | `scripts/restore_clone_content.py` |
| Install pinned dependencies | CI must reproduce the intended Windows/Linux environment | `requirements/*.txt` |
| Run pytest | Tests cover source behaviour and repository invariants | JUnit XML and Markdown report |
| Measure coverage | A green test suite must not hide coverage regression | `coverage.xml`, `htmlcov/` |
| Enforce the coverage threshold | Branch and line coverage must remain above the repository baseline | `[tool.coverage.report] fail_under = 95` |
| Publish artefacts | Human-readable and machine-readable results survive outside terminal scrollback | GitHub job summary, Actions artefacts, GitLab reports |

## Evaluation criteria

CI/CD changes are evaluated on the following dimensions:

- **Reproducibility:** the same pinned interpreter and report runner run locally
  and in CI.
- **Cross-platform parity:** Windows 3.14.5 and Ubuntu 3.12.3 are the intended
  legs; registered skips must name platform limitations.
- **Signal quality:** failures must identify the exact test, file and reason.
- **Coverage relevance:** coverage is measured for `python/`, with branch
  coverage enabled, rather than treated as a decorative percentage.
- **Documentation consistency:** suite counts, dependency pins, README structure
  and progress logs must agree with guards and live files.
- **Security and credentials:** secrets are never written into workflows or
  prompts, and `.env` remains excluded.
- **Cost:** unnecessary matrix jobs, heavyweight lint migrations and large
  free-tier model runs should not be added without a matching benefit.

## Dependency and Ruff findings: 9 December 2026

The Windows environment upgrade produced these findings:

- `pip check` was clean before and after the upgrade.
- `requirements_sync.py --outdated` found 49 outdated packages.
- After automatic upgrades, only `mpmath` remained outdated.
- `mpmath 1.4.1` was incompatible with SymPy 1.14.0, so `mpmath 1.3.0` was
  restored. The remaining-package state is not a broken environment.
- Ruff was added to Tier B as version `0.17.6`.
- Repository-wide Ruff found 246 existing findings. They were not all fixed
  automatically because 35 unsafe fixes exist and a bulk migration can change
  teaching scripts outside the current task.
- The changed CI guard file was formatted by Ruff and passed changed-file lint.
- pytest-asyncio reported a deprecation warning, so
  `asyncio_default_fixture_loop_scope = "function"` was set explicitly.
- The first post-upgrade suite found stale dependency-catalogue pins and a
  missing Ruff declaration. Those documentation and source-declaration guards
  were corrected; the final suite passed 1576 tests.

## Style decisions

- Use the pinned `.venv-win` Python for Windows commands.
- Use `.venv-wsl/bin/python` for Linux/WSL commands.
- Never use bare `python` or `python3` for repository verification.
- Preserve British English in repository documentation.
- Use Conventional Commit subjects with a scope.
- Use `ci(...)` for workflows, `build(requirements...)` for dependency pins,
  `test(...)` for test guards and `docs(...)` for progress records.
- Avoid broad Ruff rewrites of teaching material. Fix only the files relevant
  to the current task unless a repository guard requires otherwise.
- Preserve exactly two trailing newline characters in Python files and LF text
  line endings.

## Commands

```powershell
# Dependency audit and optional outdated listing
.venv-win\Scripts\python.exe requirements\requirements_sync.py --outdated

# Resync compiled Windows manifests
.venv-win\Scripts\python.exe requirements\requirements_sync.py

# Verify dependency health
.venv-win\Scripts\python.exe -m pip check

# Run the full suite
.venv-win\Scripts\python.exe -m pytest

# Run pytest through the CI report and coverage entry point
.venv-win\Scripts\python.exe scripts\test_report.py --cov --cov-report=term-missing --cov-report=xml:coverage.xml --cov-report=html:htmlcov

# Lint the files changed for the current task
.venv-win\Scripts\python.exe -m ruff check tests\test_scripts\test_ci_configuration.py

# See concise repository-wide Ruff totals
.venv-win\Scripts\python.exe -m ruff check . --statistics
```

## GitHub Copilot and OpenCode integration

GitHub Copilot and OpenCode are treated as complementary tools, not as
authority over repository evidence:

- **GitHub Copilot** is used for editor context, code changes and concise
  mechanical work. It operates against the files and tools in the current
  workspace.
- **OpenCode** is used for repo-wide planning, multi-file changes, model
  routing and historical session records. Its model selection is documented
  in `agentic_models/AGENTS.md`, `MODEL_ALLOWANCE.md` and
  `TASK_MODEL_GUIDE.md`.
- Both tools must run the repository's pinned interpreter and confirm changes
  through pytest and relevant guards.
- Repository facts win over model prose: tests, git history, coverage reports,
  requirement audits and CI artefacts are evidence.
- A model that is not suitable for a task should recommend alternatives rather
  than overreach. The task-to-model guide defines test, verification,
  documentation and whole-repository roles.

## Worktree integration

GitHub Copilot's CLI creates linked worktrees under
`C:\Users\A.I.M\C.S\copilot-worktrees\<repository>\<session>`, one per agent
session. The folder is disposable: the 30 November 2026 cleanup removed all
three then-existing worktrees with nothing lost, because a worktree carries
no state the repository does not. Two consequences were re-measured on
10 December 2026 by probing `Data-Science-Project` at `b096f45`:

- **No venv, by design.** Both venvs are gitignored, so a fresh worktree has
  no interpreter of its own and a bare `python -m pytest` fails for the same
  reason it does in any other directory. Run the suite with the host
  checkout's interpreter by absolute path - `.venv-win\Scripts\python.exe`
  from Windows or `.venv-wsl/bin/python` from WSL.
- **Restore before the suite.** Git carries neither empty directories nor
  gitignored fixtures, so the first suite run in a fresh worktree fails
  `TestReadmeArchitectureTree::test_every_entry_the_tree_claims_exists` on
  every folder the architecture tree claims. `scripts/restore_clone_content.py`
  is the fix, and it is the first step both CI pipelines take for the same
  reason; it is a no-op on a working copy that already has everything.

With those two steps a worktree matches the host: 1579 passed with the one
conditional skip (`python/sandbox/aim.py`, local-only material no clone or
worktree can carry) against the host's 1580, in the same minute of runtime.
The mirror checks hold too, because a linked worktree shares the parent's
config and remotes - and one first probe run did show three SSH-read skips
and a seven-minute runtime, which the immediate repeat did not reproduce:
connection blips, not a worktree defect. What a worktree must never become is
a second home for edits: a working tree of a mirror is the one thing a mirror
must not have, so changes belong in the canonical checkout and a worktree is
for reading and testing.

## Free-tier model evaluation

The free tier is suitable for routine implementation, but model and route
changes should be recorded deliberately:

| Model role | Suitable work | Record the result |
| --- | --- | --- |
| Quick/small edit | One-file lint or configuration fix | Files, command and verification |
| Test/verification | Guard tests and suite runs | Test count and failing evidence |
| Documentation | Markdown reconciliation and session logs | Exact files and stale claims corrected |
| Whole-repository | Large cross-file refactors | Scope, output ceiling and verification |
| Private/sensitive | Only zero-retention routes where available | State the privacy reason |

Free route availability can change. The live console and `/models` result are
more authoritative than a dated model table. Route ceilings and privacy notes
must be rechecked rather than inferred.

## Re-check cadence

Before major commits or releases:

1. Run `requirements_sync.py --outdated` or `pip list --outdated`.
2. Run `pip check`.
3. Run the full Windows pytest suite.
4. Run the WSL suite where Windows and Linux behaviour can differ.
5. Run the changed-file Ruff command and a repository-wide Ruff statistics pass.
6. Re-run the CI report runner with coverage.
7. Update the suite count, coverage figures and session log together.
8. Push the Project and synchronise its Backup mirrors only after evidence is green.
