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
| Audit pinned dependencies | A pull request that adds a known-vulnerable pin must fail CI before install | `scripts/check_advisories.py` (OSV) |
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

# Audit the compiled manifests against the OSV advisory database
.venv-win\Scripts\python.exe scripts\check_advisories.py requirements\requirements.txt requirements\requirements-win_dev.txt requirements\requirements-wsl.txt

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

## CI failure history, classified: 22 December 2026

Every recorded failure on both mirrors, sorted by where the job stopped.
"Before pytest" means the suite never ran; "after pytest" means it ran and
reported. Evidence: GitHub's all-time run list (114 runs, 11 failures as of
23 December) and
GitLab's last 100 pipelines (38 success, 35 failed), plus the job traces that
could be pulled without a token.

### GitHub Actions: 11 failures in 114 runs

| Where | Runs | Cause |
| --- | --- | --- |
| Before pytest | 6 | Dependabot pip updates stop at `pip install`: `dependency_file_not_resolvable: tensorflow-cpu (from versions: none)`. Four were ordinary updates; two more on 23 December were **security** updates (Pillow, certifi, filelock, tornado, soupsieve, setuptools advisories in `/requirements`) and hit the same wall. |
| After pytest | 4 | Dependabot PR test runs, each on exactly two standing guards: `test_every_git_identity_is_named_in_the_review` (`dependabot[bot]` has no row in `HISTORY_REVIEW.md`) and `test_table_pins_match_the_compiled_file[B]` (pin drift from the `+331/-103` requirements rewrite). One run also tripped the known ubuntu-only ruleset-403 flake. |
| After pytest | 1 | `47536532172` on `e3e55a4` (5 Dec): hash-run guard (`scripts/propagate_shared_files.py: [41, 52, 67]`), fixed by `8f4a133`. The only GitHub run for that SHA. |

### GitLab: 35 failed pipelines

**27 June - 1 July, 19 failed.** Seventeen were rejected at creation with zero
jobs; GitLab's own `failure_reason` (from the pipeline JSON) splits them:

- `30b9454` (27 Jun 21:29) - "The pipeline failed due to the user not being
  verified", `yaml_errors: false`: an account-verification block, not config.
  Its YAML parses clean and is byte-identical to `b28b9a5`, which ran 14
  minutes later.
- The other 16 - "The pipeline failed due to an error on the CI/CD
  configuration file", confirmed verbatim on `62f6379` and `88d63fa`. All 16
  SHAs carry one defect: line 84 of `.gitlab-ci.yml` carried
  `... || echo "⚠️  Note: ..."`, and the `Note: ` colon-space turns that plain
  scalar into a YAML mapping, so `compile_aim_extension.script[1]` parses as a
  dict instead of a string - which GitLab's schema rejects. Introduced by
  `c90124c` (27 Jun 23:34), deleted by `edb674c` (1 Jul 14:32), absent from
  the current file; PyYAML reproduces the mapping on each of the 16 SHAs.

The remaining two (`b28b9a5`, `10064e0`) did run: `lintcode` failed on
ruff/black and the later stages were skipped.

**1 - 5 December, 16 failed** - every one inside a `pytest` job that had
started, never before it:

- 1 Dec: `64a304f` (43 failed, 6 errored, 2007 passed) and `070e023` (42
  failed, 6 errored, 2008 passed) - `FileNotFoundError` on
  `university_courseworks/...` paths (gitignored private content absent from
  the clone) plus shallow-history guards (`de0e45f..HEAD` missing from the
  clone).
- 1 Dec 17:49: `8edf769`, the first run after `restore_clone_content.py`
  landed (17:46) - **2 failed, 2055 passed**; the private-content class is
  gone, leaving runner-environment artefacts (`.pip-cache` README guard, an
  empty `modules` folder).
- 2 Dec: `781f1fe`, `85982d2`, `5dea544`, `7ea733a` - four failed pytest
  jobs; their recorded failures include `test_registered_counts_match_the_code`
  (`tests/test_university_courseworks/test_structure.py`). Traces were not
  pulled individually (unauthenticated requests were rate-limited, 429).
- 3 Dec: `3db33bd` (2 failed, 1558 passed) and `17b7666` (4 failed, 1556
  passed) - GitLab force-push guard (`allow_force_push is True`), commit-scope
  guards on side-branch SHAs, and the `.pip-cache` README guard.
- 4 Dec: `10cefdd` - 1 failed, 1560 passed, only the `.pip-cache` README
  guard (914 `http-v2` folders on the runner's disk); GitHub passed the same
  SHA.
- 5 Dec: `e3e55a4` - the hash-run guard, 1 failed, 1565 passed, on both
  mirrors; fixed by `8f4a133`.

`0b2d3ea`, `6be0eaa`, `5f9c35d`, `230842f` and the second `3db33bd` pipeline
were confirmed to hold a started `pytest` job (job IDs fetched) but their
failure tables were not pulled line by line - same 429 rate limit. Every
December failure above is a guard or a missing file *after* the suite ran.

**Syntax and collection errors: none, on either mirror.** Across every trace
pulled, `SyntaxError`, `ERROR collecting` and `ModuleNotFound` appear zero
times. The only collection abort on record is local - the 16 Dec SAC
`_middle_term_computer` import refusal - and it never reached CI.

## Expected-output audit: 22 December 2026

An AST walk over the 25 collected test modules asked three questions of the
1435 test functions: does a test that takes an expected value actually assert
it, do two calls with the same input demand different outputs, and does one
expected value survive varied inputs? The script was a throwaway in the
session's Temp directory; the method and the numbers are recorded here.

**Expectations asserted.** 1123 of the 1435 functions assert an expected
output - 360 literal `==`, 771 membership, 25 ordering - and 29 assert an
expected exception. The 39 parametrized functions expand to 186 collected
cases (112 literal, 74 dynamic), and 1435 - 39 + 186 = 1582, the suite count
exactly.

**Findings.**

- Unused expected arguments: **0**.
- Same input, different expected output: **0**.
- One expected value across varied inputs: **0**.
- One cross-test conflict, triaged as a **false positive**:
  `module._entry([])` returns `1` in
  `test_an_escaped_failure_is_one_line_not_a_traceback` and `130` in
  `test_a_stop_by_hand_exits_130` - the two tests monkeypatch different
  `main` implementations (`RuntimeError` versus `KeyboardInterrupt`), so the
  inputs are not the same input after all.
- Parametrized coverage: 39 functions - 29 with literal cases, 10 dynamic
  (`sorted(FIXTURES)`, `CAPS`, `ARTEFACTS`). The four fully-literal ones were
  checked case by case - grade boundaries (14 cases), leap year (2), primes
  (4), roman numerals (6) - with no contradictions.

## Dependabot alert triage and WSL pin refresh: 24 December 2026

The 125 open Dependabot alerts on the default branch were read from the
GitHub API on 24 December 2026 and compared with the three manifests. They
are 92 distinct advisories across six packages (`pillow`, `certifi`,
`filelock`, `setuptools`, `soupsieve`, `tornado`): 8 critical, 29 high,
35 medium and 53 low.

| Manifest | Open alerts | Against the old pins | After this change |
| --- | ---: | --- | --- |
| `requirements/requirements-wsl.txt` | 88 | All 88 matched the 20 October 2026 pins: pillow 12.3.0 (44), filelock 3.32.3 (39), setuptools 78.1.0 (3), certifi 2026.7.22 (1 critical), soupsieve 3.0.3 (1 high) | 87 no longer match the refreshed pins (Dependabot should close them on its next scan); 1 remains (Pillow, no fix) |
| `requirements/requirements.txt` | 34 | 33 stale (the 10 December pins are already fixed); 1 live (Pillow 13.0.0, no patched version) | Unchanged; `requirements_sync.py --check` stays CLEAN. The 33 stale alerts were dismissed as `inaccurate` (see dismissal outcome below) |
| `requirements/requirements-win_dev.txt` | 3 | All 3 stale (certifi 2026.7.22, soupsieve 3.0.4 and tornado 6.6 were already replaced by fixed pins) | Unchanged. The 3 stale alerts were dismissed as `inaccurate` (see dismissal outcome below) |

**WSL refresh.** In `.venv-wsl` the vulnerable packages were upgraded to
fixed versions: certifi 2026.10.23 to 2026.11.20, filelock 4.2.4 to 4.7.0,
setuptools 78.1.0 to 84.2.1, soupsieve 3.0.4 to 4.1.6 and tornado 6.6 to
6.6.2; pillow was already 13.0.0. `pip check` reports no broken
requirements. `requirements-wsl.txt` was then regenerated with
`.venv-wsl/bin/python requirements/requirements_sync.py --platform wsl`
(+14/-13 lines): the five pins in that manifest move to certifi 2026.11.20,
filelock 4.7.0, pillow 13.0.0, setuptools 84.2.1 and soupsieve 4.1.6, and
the regeneration also records packages the live venv already held ahead of
the October manifest (coverage 7.17.0, fonttools 4.68.0, fsspec 2026.9.0,
grpcio 1.85.0, networkx 3.7, pandas 3.1.0, pluggy 1.7.0, python-dateutil
3.0.0 and the new transitive `tzdata==2026.5`). The audit after the run is
CLEAN. The setuptools uninstall stalled on the WSL shared drive
(`p9_client_rpc`); the old 78.1.0 files listed in its RECORD (872 entries)
were removed from the Windows side and 84.2.1 was installed with WSL pip,
without an uninstall step.

**Remaining work.** Only Pillow advisory `GHSA-rr9w-vmjp-9cg9`
(CVE-2026-137940, medium, `ImageMath` division overflow, no patched version
yet) still matches a current pin; it is carried in both
`requirements.txt` and `requirements-wsl.txt`, and the repository uses
Pillow only to write QR PNGs and reopen them in a test. The 36 stale
Windows alerts needed no manifest edit and were dismissed as `inaccurate`
with pin comments once they were still open after the push (see the
dismissal outcome below). Dependabot pull requests stay blocked at
`tensorflow-cpu` resolution (see the failure history above), so local venv
upgrades plus `requirements_sync.py` remain the working route.

**Verification.** Windows: 1591 passed in 117.90 s. WSL: 1590 passed,
1 skipped (the registered `gh` skip) in 223.64 s. Both suites ran against
the refreshed `requirements-wsl.txt` at `ba0f078` with both Project mirrors
level.

**Dismissal outcome: 24 December 2026.** Once `ba866a4` was pushed (both
Project mirrors level, GitHub `main` at `a10d6a3`), the open alerts were
read from the GitHub API again. Dependabot had not rescanned yet - the
newest update on an open alert was 22 December 2026 - so no alert had
closed since the push. The 36 stale Windows alerts were still open and were
dismissed as `inaccurate` (GitHub has no "fixed" dismissal reason), each
with a comment naming the manifest, the current pin and the first patched
version: 33 in `requirements.txt` (filelock 30, certifi 1, setuptools 1,
soupsieve 1) and 3 in `requirements-win_dev.txt` (certifi 1, soupsieve 1,
tornado 1). That left 89 open alerts: 2 no-fix Pillow alerts for
`GHSA-rr9w-vmjp-9cg9` (medium, `<= 13.0.0`; #221 in `requirements.txt` and
#220 in `requirements-wsl.txt`) and 87 WSL alerts that no longer match the
refreshed pins (pillow 43, filelock 39, setuptools 3, certifi 1,
soupsieve 1), waiting for Dependabot's next scan to close them. API states
after the dismissals: 89 open, 36 dismissed (all `inaccurate`), 88 fixed
(unchanged).

**Recheck at `9e1132f`: 24 December 2026.** Once both Project mirrors were
level at `9e1132f` (the win_dev advisory-audit commit, on top of the
refreshed WSL pins), the alerts were read from the GitHub API again and the
state was unchanged: **89 open**, **88 fixed** and **36 dismissed**. The
open alerts are 88 in `requirements/requirements-wsl.txt` (pillow 44,
filelock 39, setuptools 3, certifi 1, soupsieve 1, including the no-fix
Pillow alert #220) and the one no-fix Pillow alert #221 in
`requirements/requirements.txt`. The newest update on any open alert is
22 December 2026 (Pillow #220 and #221), so Dependabot has not rescanned
and the 87 stale WSL alerts have not closed. The WSL pins are already past
the vulnerable ranges (filelock 4.7.0 against `< 4.3.0`, certifi 2026.11.20
against `< 2026.10.18`, setuptools 84.2.1 against `< 84.1.0`, soupsieve
4.1.6 against `< 4.0.0`); the stale alerts wait for the next scan.

## Dependency advisory check: 24 December 2026

CI now checks all three compiled manifests against the OSV advisory database
before installing anything. `scripts/check_advisories.py` reads every
`name==version` pin, sends the pins to the public OSV batch API and exits 1
on any advisory outside the accepted-risk allowlist, printing the package,
version, advisory id, aliases, fixed versions when present and summary.
Both `.github/workflows/tests.yml` (each matrix leg) and `.gitlab-ci.yml`
run it on `requirements.txt`, `requirements-win_dev.txt` and
`requirements-wsl.txt` before the install step, so a vulnerable pin in any
compiled manifest fails before it reaches site-packages. The script uses
only the standard library and needs no extra install.

The only accepted risk is `("pillow", "GHSA-rr9w-vmjp-9cg9")`, the no-fix
Pillow advisory recorded above. The allowlist entry names the package and
advisory id; an entry that matches no finding fails the check too, so an
accepted risk cannot outlive the pinned version or the fixed release.
`+cpu`-style local version labels are stripped for the OSV lookup.

Checked on 24 December 2026: the live check passes all three manifests (231
pins: 54 in `requirements.txt`, 102 in `requirements-win_dev.txt` and 75 in
`requirements-wsl.txt`) with the two accepted Pillow findings and none in the
Windows dev manifest; `tests/test_scripts/test_check_advisories.py` covers
parsing, allowlisting, local-version stripping, malformed responses and
failure paths offline; and `tests/test_scripts/test_ci_configuration.py`
guards that both CI files call the checker on all three manifests and keep it
before `pip install`.

**Verification.** Windows: 1609 passed. WSL: 1608 passed, 1 skipped (the
registered `gh` skip; 1609 collected).

## CI failure and expected-output check: 24 December 2026

The failed runs after the advisory commits, their root causes, and the
expected output of a green run.

- `2df3da4` (24 December 02:35 UTC) failed both GitHub legs (run
  51492805959) and GitLab pipeline 81 at the hash-run guard:
  `scripts/check_advisories.py: [38]` had a run of three or more `#` lines.
  Fixed in `9e1132f` by turning the block into a triple-quoted string. Run
  51508069210 and GitLab pipeline 82 then succeeded on both legs.
- `c120ace` (24 December 14:08 UTC) passed Windows and GitLab pipeline 83,
  and failed the GitHub Ubuntu leg (run 51601448962, job 159494052245) on
  one test: `test_github_project_ruleset_is_active_and_blocks_force_pushes`
  reported "the GitHub rulesets API is unreadable (403)" (1594 passed,
  9 skipped, 1 failed). The cause is GitHub's unauthenticated limit of 60
  requests per hour per IP, which hosted runners share. The failed job was
  re-run and succeeded (job 159496634213). To stop the repeat, the workflow's
  report-runner step now passes `GITHUB_TOKEN`, and `_get` in the branch
  protection guard retries a GitHub 403 once with that token; the first read
  stays unauthenticated. The history table above stays at its 23 December
  snapshot. Five offline tests in `TestRulesetApiRetryHandlesSharedRunnerLimits`
  cover the retry: a GitHub 403 retried once with the token, the first read
  left unauthenticated, no token means no retry, a GitLab 403 and a GitHub
  404 never retried, and a second 403 reported as unreadable.
- The Dependabot Updates run 51483626607 (24 December 01:34 UTC) failed
  before any test with the same three errors as earlier runs: `filelock` and
  `soupsieve` "Could not find a version that satisfies the requirement
  tensorflow-cpu (from versions: none)" and `pillow`
  `security_update_not_found` for 13.0.0 (no fixed release). Nothing local
  can clear that wall.

**Expected output of a green run.** With the retry guard tests added, the
suite has 1609 collected cases on both platforms. In CI both legs report
**1600 passed, 9 skipped, 0 failed, 0 errors** (1609 parsed from the JUnit
XML). The 9 skips are the untracked `python/sandbox/aim.py` (1), no `backup`
remote in the clone (1), and the SSH-only mirror and Backup comparisons (7).
Locally the same tree reports 1609 passed on Windows, and 1608 passed plus 1
skipped on WSL (the `gh` skip). Before those 5 tests the green runs at
`9e1132f` and the successful `c120ace` re-run reported 1595 passed and 9
skipped out of 1604, and still print `check_advisories: CLEAN - 3
manifest(s), 231 pins, 2 accepted advisory finding(s)` before install.

## CI consistency improvements: 24 December 2026

After the retry guard and the 1609-case run, the CI files, the project
metadata and the two local environments were brought into line:

- **Node 24 action majors.** GitHub removed Node 20 from hosted runners on
  23 September 2026, so the older tags warn on every run.
  `.github/workflows/tests.yml` now uses `actions/checkout@v7`,
  `actions/setup-python@v7` and `actions/upload-artifact@v7`.
- **Manifest-keyed pip cache on GitLab.** `.gitlab-ci.yml` used the fixed
  key `pip-wsl`. It now hashes `requirements/requirements-wsl.txt` with the
  prefix `pip-wsl`, so a changed pin starts a fresh cache instead of reusing
  wheels resolved for older pins. The GitHub leg already keyed its cache on
  the matrix manifest.
- **Python floor and formatter targets.** `pyproject.toml` now declares
  `requires-python = ">=3.12"`, the older of the two pinned interpreters
  (Windows 3.14.5, WSL/Linux 3.12.3), and `[tool.black] target-version` is
  `["py312", "py314"]`, so formatting stays parseable on both venvs.
- **GitHub check without `gh`.** `scripts/sync_backup.py` now reads the
  Actions runs from the public REST API when `gh` is not installed, sending
  `GITHUB_TOKEN` or `GH_TOKEN` as a bearer header when exported. Both paths
  share one verdict function and the same JSON shape. This closes the local
  WSL skip: the Backup green check now runs on both venvs.
- **Guards.** `tests/test_scripts/test_ci_configuration.py` gained three
  tests: the CI Python versions match the documented venvs, the two Linux
  legs install the same manifest and key their caches on it, and the
  workflow no longer uses the old Node 20 action tags. The repo doc-number
  guard file gained four offline tests for the `gh` and REST paths and their
  error handling. None of the seven tests uses the network.

**Expected output of a green run.** The suite has 1634 collected cases on
both platforms. Locally Windows reports **1634 passed** and WSL reports
**1634 passed, 0 skipped**. In CI both legs are expected to report
**1625 passed, 9 skipped, 0 failed, 0 errors** (1634 parsed from the JUnit
XML): the 9 skips are the untracked `python/sandbox/aim.py` (1), no
`backup` remote in the clone (1), and the SSH-only mirror and Backup
comparisons (7). The advisory audit line is unchanged:
`check_advisories: CLEAN - 3 manifest(s), 230 pins, 2 accepted advisory
finding(s)`.

**Observed run at `5aa4607`.** The change was committed and pushed to both
mirrors on 24 December 2026; local, GitHub and GitLab `main` were level at
`5aa4607ef72bb2a65b88e95584f926536e1598be`.

- **GitHub Actions** run `51627021781` passed on both legs.
  `ubuntu-latest / py3.12` (job `159576729366`) and
  `windows-latest / py3.14` (job `159576729871`) each printed the advisory
  line above and `1607 passed, 9 skipped`, and parsed 1616 test cases from
  the report XML.
- **GitLab** pipeline `85` (`3244407364`) passed; its `pytest` job
  `19294850708` ran for 175.4 s. The job trace needs a token, so only the
  pass status and duration were read from the public API.

## Dependabot PR triage and manual bump: 26 December 2026

Backup Dependabot PRs #23 (`ruff` 0.17.6 → 0.17.8) and #24 (`mypy` 2.4.1
→ 2.5.0) failed on both platforms (Ubuntu py3.12 and Windows py3.14) on
the same two guards:

- `test_every_git_identity_is_named_in_the_review`: the Dependabot commit
  adds the author identity `dependabot[bot]`, which `HISTORY_REVIEW.md`
  does not name (and does not name on `main`, because Dependabot commits
  never land there).
- `test_table_pins_match_the_compiled_file[B]`: the compiled
  `requirements-win_dev.txt` carries the new pin while the Tier B table in
  `DEPENDENCIES.md` still states the old one (ruff 0.17.6 / mypy 2.4.1).

The PRs also rewrote `requirements-win_dev.txt` from 105 to 333 lines in
pip-compile's default layout, a format `requirements_sync.py` never
produces. The venvs are not the cause: Backup's `.venv-win` held ruff
0.17.6 and mypy 2.4.1, matching its pins, so a manifest-only bump would
also fail the sync audit.

**Fix.** Followed the house route (Dependabot PRs are never merged): in
Data-Science-Project, upgraded `.venv-win` to ruff 0.17.8 and mypy 2.5.0,
ran `requirements_sync.py` (only those two lines changed in the manifest),
and updated both Tier B rows in `DEPENDENCIES.md`. Verified: audit CLEAN,
`pip check` clean, ruff at the 251 baseline, Windows 1634 passed in
112.83 s and WSL 1634 passed in 216.92 s. Pushed as `60029fd`; GitHub run
`51975754839` passed on both legs and GitLab pipeline `89` passed. Closed
Backup PRs #23 and #24 with a superseding comment; the next sync from
Project carries the bump into the Backup mirror.

## Observed run at `7777e47`: 27 December 2026

The 27 December Freebuff source docs commits (`e68ea08`, `7777e47`) were
pushed to both Project mirrors on 27 December 2026; local, GitHub and
GitLab `main` were level at
`7777e47125881eb1cab7ef86ca279b3d9fcbea0a`. No test was added or removed,
so the standing expected output above still applies (1634 collected,
1625 passed and 9 skipped in CI).

- **GitHub Actions** run `52115989434` (`tests`) passed on both legs:
  `ubuntu-latest / py3.12` (job `161149583888`) and
  `windows-latest / py3.14` (job `161149584261`), 13:31:22Z to 13:34:04Z.
- **GitLab** pipeline `93` (`3252368749`) passed; its `pytest` job
  `19338828322` ran for 175.2 s. The job trace needs a token, so only the
  pass status and duration were read from the public API.

On 28 December 2026 the weekly automation synced the Backup mirrors from
`c8455be` to `7777e47` and verified the push on both Backup push URLs.
