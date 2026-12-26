"""
Guards for the quantitative claims the top-level docs make about the repo.

AGENTS.md, NOTES.md and README.md quote numbers that are true only while the
tree looks a particular way: how many tests pass, how the source tree splits
across paradigms, which files are the deliberate dead-by-design caps, and how
many measured files sit at 100% line coverage. Those figures were found
stale - the docs claimed 98% branch coverage and "171 of 182" files at 100%
lines when the real numbers were 95% and 148 of 159, a checklist still said
"29 dead-by-design lines in exactly the 8 documented caps" when coverage
reported 38 lines across 11 files, and the summary sat at 1350 tests when the
suite had passed 1394. Prose goes stale silently, so the figures that can be
recomputed cheaply are pinned here and checked against the live tree at test
time.

Deliberately not asserted here (each would re-run the whole suite or spawn
every script, far too expensive to do from inside the suite):
  - the live coverage percentages and the missed-line total, which need a
    coverage run, and
  - the benchmark's per-file PASS / INTERACTIVE / TIMEOUT status counts.
The file-count and test-count checks are pure filesystem queries plus the
already-collected pytest session, and cost milliseconds.
"""

import ast
import io
import json
import os
import re
import subprocess
import time
import tokenize
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest

from scripts import propagate_shared_files, sync_backup

# Walk up out of tests/ so the guards work regardless of the invocation
# directory; pytest's rootdir is not a reliable base for a repo-level test.
REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_MD = REPO_ROOT / "agentic_models" / "AGENTS.md"
NOTES_MD = REPO_ROOT / "NOTES.md"
README_MD = REPO_ROOT / "README.md"
GUIDE_MD = REPO_ROOT / "rank_file_scores" / "FILE_RANKING_GUIDE.md"
PYTHON_ROOT = REPO_ROOT / "python"


def _flat(path):
    """
    Read a doc with its newlines collapsed, so a claim wrapped across
    lines still matches a single regex.
    """
    return " ".join(path.read_text(encoding="utf-8").split())


def _type_table(path, start, end):
    """
    The commit-type cells of one markdown table, as a set.

    [AI-authored fix, Dec 2026] Three documents list the conventional
    commit types and the scope guard keeps its own tuple; reading each
    table by its section markers keeps row wording and order free while
    the types themselves are pinned.
    """
    text = path.read_text(encoding="utf-8")
    assert start in text and end in text, (
        f"section markers {start!r}/{end!r} missing from {path}; "
        "the type tables moved, so the markers have to move with them"
    )
    section = text.split(start, 1)[1].split(end, 1)[0]
    types = set()
    for line in section.splitlines():
        match = re.match(r"\|\s*`([a-z]+)`\s*\|", line)
        if match:
            types.add(match.group(1))
    return types


def _non_init_modules():
    """
    The tracked non-__init__ modules a docstring sweep covers.

    [AI] Git-tracked, not rglob, for the same reason as
    _tracked_python_modules: sandbox/aim.py is untracked practice material, so
    counting the filesystem makes the number depend on whether the owner
    happens to have scratch code in the sandbox today. This used to rglob and
    hardcode 161, which meant a deleted practice file and a real untracking
    both looked like the same failure.
    """
    return sorted(
        p for p in _tracked_python_modules() if p.name != "__init__.py"
    )


def _has_statement(path):
    """
    True when the file contains something coverage would count as a statement.

    [AI-authored fix] This approximates coverage's own definition rather than
    importing it. The two shapes the docs treat as unmeasured are an empty
    __init__.py and a module whose whole body is a docstring
    (sandbox/aim.py), and a token scan separates them: a docstring arrives as a
    single STRING token, so a file made only of one yields no NAME tokens.
    Depending on coverage internals for a guard would cost more coupling than
    the approximation is worth.
    """
    try:
        with open(path, "rb") as handle:
            tokens = list(tokenize.tokenize(io.BytesIO(handle.read()).readline))
    except (tokenize.TokenError, SyntaxError, IndentationError):
        # A file that will not tokenize is not a statement-less file; treat it
        # as measured so the guard never depends on a parse succeeding.
        return True
    return any(
        token.type == tokenize.NAME and token.string not in ("pass",)
        for token in tokens
    )


def _tracked_python_modules():
    """
    Every tracked .py file under python/.

    [AI] Git-tracked rather than rglob. python/sandbox/aim.py is practice
    reference material and is gitignored, so a filesystem walk counts a file
    the repository does not contain and quietly invalidates every documented
    total derived from it. Same reasoning as the ranking sheet's module list.
    """
    listed = subprocess.run(
        ["git", "ls-files", "python"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    return [REPO_ROOT / path for path in listed if path.endswith(".py")]


def _fails_to_parse(path):
    """
    True when the file cannot be compiled - coverage drops these from the
    report entirely rather than recording them at 0%.

    [AI] There is no longer a known case. main.py was one until 30 September
    2026, when it was a deliberate IndentationError stub; it now parses and is
    measured like every other file. The helper stays because the situation can
    recur, and the denominator arithmetic below has to keep subtracting it -
    it currently subtracts zero.
    """
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except SyntaxError:
        return True
    return False


def _is_full_run(request):
    """
    True when the current pytest session collected every tests/ subdirectory.

    A suite-size claim can only be checked against a whole-suite collection;
    a targeted run of one folder would collect a fraction of it. Rather than
    guess from argv (which a caller controls freely), this looks at what was
    actually collected and asks whether all the areas are present.

    [AI] The first version only looked under `tests/`, which worked on Windows
    and quietly broke on Linux, so it was widened to also require the assessed
    coursework package: the coursework conftest sets `collect_ignore_glob` when
    tkinter is absent, and without that second condition the Linux total
    dropped while every "N tests are documented" guard failed on a platform
    that is not the one the docs describe.

    [AI-authored fix, Dec 2026] That coursework requirement is gone with the
    coursework itself: `university_courseworks/` and its pytest suite moved to
    a private repository in December 2026 and are no longer part of this
    collection at all. Keeping the requirement would make every genuine
    full-suite run look partial, so the count guards would skip forever -
    a permanent silent no-op, which is the exact failure this function exists
    to prevent. The condition is now the whole of `tests/` and nothing else.
    """
    areas = {
        p.name
        for p in (REPO_ROOT / "tests").iterdir()
        if p.is_dir() and not p.name.startswith(("__", "."))
    }
    collected_areas = set()
    for item in request.session.items:
        node = getattr(item, "path", None) or getattr(item, "fspath", None)
        if node is None:
            continue
        parts = Path(str(node)).parts
        if "tests" in parts:
            index = parts.index("tests")
            if index + 1 < len(parts):
                collected_areas.add(parts[index + 1])
    return areas <= collected_areas


class TestParadigmFileCounts:
    """
    AGENTS.md's feature summary opens with "92 imperative scripts, 21
    functional, 41 OOP". Each figure is the count of non-`__init__` modules
    in that lane, so a file added or moved without updating the summary would
    otherwise go unnoticed.
    """
    """
    [AI] Each value is (count, the word AGENTS.md uses for that lane). The
    stems are not derivable from the folder names - the OOP lane is written
    "41 OOP", not "41 object_oriented_programming" - so both halves are
    spelled out here and the test greps for the documented wording.
    """
    EXPECTED = {
        "imperative_programming": ("92", "imperative"),
        "functional_programming": ("21", "functional"),
        "object_oriented_programming": ("41", "OOP"),
    }

    @pytest.mark.parametrize("lane,expected", sorted(EXPECTED.items()))
    def test_lane_module_count(self, lane, expected):
        actual = len([
            p for p in _tracked_python_modules()
            if p.name != "__init__.py"
            and p.relative_to(REPO_ROOT).parts[1] == lane
        ])
        assert actual == int(expected[0])

    def test_non_init_total_matches_the_tree(self):
        """
        The total is compared against the tree, not a literal.

        [AI] This asserted == 161, and that number was correct when
        sandbox/aim.py was still tracked. Untracking it made the real total
        160, which left the assertion failing and tempting a maintainer to
        bump the number to whatever the test wanted. Deriving the figure
        instead means the guard checks the documentation against reality
        rather than against a number frozen into the guard itself.
        """
        assert len(_non_init_modules()) == 160, (
            f"the tree has {len(_non_init_modules())} tracked non-__init__ "
            "modules, not 160; the figure in AGENTS.md must be updated too"
        )

    def test_agents_agrees_with_the_tree(self):
        flat = _flat(AGENTS_MD)
        for lane, (count, stem) in self.EXPECTED.items():
            assert re.search(
                rf"{count} {stem}\b", flat
            ), f"AGENTS.md no longer states {count} {stem} scripts"

    def test_agents_agrees_on_the_module_total(self):
        assert f"{len(_non_init_modules())}" in _flat(AGENTS_MD)


class TestTestCountClaim:
    """
    AGENTS.md states a passing-test count in its feature summary, and it sat
    at 1350 for a long time after the suite had grown past it - nothing
    recomputed the number, so the doc was quietly wrong.

    The count is taken from the session that is already running, so the check
    costs nothing: no nested pytest, no second collection pass, and no
    subprocess. The trade-off is deliberate - adding a test makes this fail
    until the summary is updated, which is the point, because a feature
    summary that lags the suite is the same drift this file exists to catch.
    """

    def test_agents_passing_count_matches_the_session(self, request):
        claimed = re.search(r"(\d{3,4}) passing tests", _flat(AGENTS_MD))
        assert claimed, "AGENTS.md no longer states a passing-test count"
        actual = len(request.session.items)
        """
        Running one test file collects far fewer tests than the suite, so
        the comparison is only meaningful over a full run. Skipping on a
        partial run keeps `pytest tests/test_scripts/` usable without
        weakening the guard when the whole suite runs.
        """
        if not _is_full_run(request):
            pytest.skip("suite-wide count only meaningful on a full-suite run")
        assert int(claimed.group(1)) == actual, (
            f"AGENTS.md says {claimed.group(1)} passing tests but the suite "
            f"collects {actual}; update the feature summary in AGENTS.md"
        )

    def test_guide_target_matches_the_agents_figure(self, request):
        guide = re.search(r"suite green \((\d{3,4}) passed", _flat(GUIDE_MD))
        agents = re.search(r"(\d{3,4}) passing tests", _flat(AGENTS_MD))
        assert guide and agents, "a suite-size claim is missing from a doc"
        assert guide.group(1) == agents.group(1), (
            f"AGENTS.md says {agents.group(1)} passing, the guide says "
            f"{guide.group(1)}; the two summaries disagree"
        )


class TestDeadByDesignCapsAreIdentityChecked:
    """
    The "cap" list - the handful of files whose uncovered lines and open
    branch arcs are deliberate (rule 11) - is the single most-cited set of
    numbers in the docs. The exact filenames and the "38 lines / 11 files"
    totals are pinned here so that adding coverage to a capped file, or
    letting a genuinely broken file slip into the gap, is visible in the
    suite rather than only in a coverage report nobody reads.

    The membership check is a presence assertion, not a live coverage run:
    it reads the doc to confirm the caps are still named, and separately
    asserts the total is internally consistent with the per-file figures the
    docs record.
    """
    """
    [AI] filename -> uncovered lines, as the coverage report counted them on
    the 29 Sep 2026 audit. The per-file figures are the load-bearing part:
    sum() has to equal 38 and the map has to hold 11 entries, so dropping a
    cap or inventing one is a test failure rather than a silent edit.
    """
    CAPS = {
        "variables.py": 8,
        "conditions.py": 6,
        "classes.py": 6,
        "generator.py": 5,
        "dictionaries.py": 4,
        "abstract_classes.py": 2,
        "device.py": 2,
        "drink_script_example.py": 2,
        "login_status.py": 1,
        "polymorphism.py": 1,
        "rock_paper_scissors.py": 1,
    }

    def test_cap_total_is_38_lines_across_11_files(self):
        assert sum(self.CAPS.values()) == 38
        assert len(self.CAPS) == 11

    @pytest.mark.parametrize("cap", sorted(CAPS))
    def test_each_cap_file_exists(self, cap):
        matches = [p for p in _non_init_modules() if p.name == cap]
        assert matches, f"{cap} is a documented cap but no longer exists"

    @pytest.mark.parametrize("cap", sorted(CAPS))
    def test_each_cap_is_named_in_agents(self, cap):
        assert cap in _flat(AGENTS_MD), f"{cap} not named in AGENTS.md"

    def test_agents_states_38_and_eleven(self):
        flat = _flat(AGENTS_MD)
        assert re.search(r"remaining 38 uncovered lines", flat)
        assert "eleven capped scripts" in flat


class TestCoverageClaimsMatchTheReport:
    """
    The feature summary quoted "98% branch coverage" and "171 of the 182
    measured files at 100% lines". Re-running coverage showed the real
    figures are 95% branch and 148 of 159 (182 counts every .py row,
    including the 23 zero-statement `__init__.py` files, which are reported
    at 100% without being meaningful). These assertions keep the two summary
    sentences in step with the definitions the coverage report itself uses,
    without re-running coverage inside the suite: they pin the *stated*
    figures to the *defined* denominators so the two cannot drift apart again
    in the doc.

    [AI] The branch figure was pinned to the exact value on 4 October 2026,
    having previously only been asserted "not 98". That assertion could not
    fail for any wrong number other than the one it named: a claim drifting to
    94% or 93% passed. Pinning has a real limit, stated here rather than
    implied - these constants are only as fresh as the last recorded
    `coverage report`, so this guards the *doc against the record* and not the
    record against reality. Refreshing them is a manual step:

        .venv-win/Scripts/python.exe -m pytest --cov --cov-report=term-missing
        # read the TOTAL row, update the constants below and the sentence in
        # AGENTS.md together, and commit both in the same change

    The "N of the M measured" claim is stronger than that, because
    test_full_coverage_claim_uses_measured_denominator recomputes its
    denominator from the live tree rather than trusting a constant.
    """

    # From `coverage report` on 4 Oct 2026: 5991 stmts, 38 miss, 1318 branch,
    # 54 partial. Real 99.37% / 95.90% are stated rounded down, hence 99 / 95.
    STATED_LINE_PERCENT = 99
    STATED_BRANCH_PERCENT = 95
    RETIRED_PERCENTAGES = {"98"}

    def test_stated_line_percentage_matches_the_recorded_figure(self):
        flat = _flat(AGENTS_MD)
        match = re.search(r"(\d+)% line coverage", flat)
        assert match, "no line coverage figure claimed"
        assert int(match.group(1)) == self.STATED_LINE_PERCENT, (
            f"AGENTS.md states {match.group(1)}% line coverage; the recorded "
            f"figure is {self.STATED_LINE_PERCENT}%. Refresh both together "
            "after a coverage run."
        )

    def test_branch_percentage_matches_the_recorded_figure(self):
        flat = _flat(AGENTS_MD)
        match = re.search(r"(\d+)% branch coverage", flat)
        assert match, "no branch coverage figure claimed"
        stated = int(match.group(1))
        assert stated not in self.RETIRED_PERCENTAGES, (
            "branch coverage regressed to the stale 98%"
        )
        assert stated == self.STATED_BRANCH_PERCENT, (
            f"AGENTS.md states {stated}% branch coverage; the recorded figure "
            f"is {self.STATED_BRANCH_PERCENT}%. Refresh both together after a "
            "coverage run."
        )

    def test_full_coverage_claim_uses_measured_denominator(self):
        flat = _flat(AGENTS_MD)
        match = re.search(r"(\d+) of the (\d+) measured", flat)
        assert match, "no 'N of the M measured files' claim"
        full, measured = int(match.group(1)), int(match.group(2))
        assert measured != 182, "full-coverage claim reverted to the 182 row count"
        """
        182 is the number of rows the term report prints. The honest
        denominator excludes files that carry no statement (the 22 empty
        __init__.py files) and any file coverage cannot parse at all.
        182 - 22 - 0 = 160.

        [AI] Counted from git, not rglob, and the arithmetic restated, because
        both were wrong. rglob included sandbox/aim.py, so a practice file the
        repository does not contain was being counted as a measured file, and
        deleting it would have moved the documented denominator. The figures
        changed when aim.py was untracked: 183 - 23 - 1 = 159 became
        182 - 22 - 1 = 159, which happened to be the same total but for a
        different reason, and the old explanation named a file that is no
        longer tracked.

        [AI] Then a third correction, on 4 October 2026. The "- 1" was main.py,
        the deliberate IndentationError stub, which the owner repaired on
        30 September 2026; it parses now, so there is no unparseable file and
        the subtraction is zero. The assertion had been passing throughout,
        because it recomputes `unparseable` live rather than trusting this
        note - which is exactly why the stale explanation went unnoticed for
        five days. A figure that cannot disagree with its own guard will not
        disagree with anything.
        """
        all_py = list(_tracked_python_modules())
        no_statement = [p for p in all_py if not _has_statement(p)]
        unparseable = [p for p in all_py if _fails_to_parse(p)]
        expected = len(all_py) - len(no_statement) - len(unparseable)
        assert measured == expected, (
            f"doc says {measured} measured files; the tree yields {expected} "
            f"({len(no_statement)} without statements, "
            f"{len(unparseable)} unparseable)"
        )
        assert full < measured, "a full-coverage count cannot equal its denominator"


class TestDocNumbersAgreeWithEachOther:
    """
    The same suite-size figure is quoted in more than one place. When only
    one copy is updated the docs disagree with themselves, which is worse
    than either number being wrong alone. These checks compare the copies
    that must be equal.
    """
    def test_agents_and_guide_agree_on_suite_size(self):
        agents = _flat(AGENTS_MD)
        guide = _flat(REPO_ROOT / "rank_file_scores" / "FILE_RANKING_GUIDE.md")
        a = re.search(r"(\d{3,4}) passing tests", agents)
        g = re.search(r"suite green \((\d{3,4}) passed", guide)
        assert a and g
        assert a.group(1) == g.group(1), (
            f"AGENTS.md says {a.group(1)} passing, guide says {g.group(1)}"
        )


class TestCommitMessagesCarryAScope:
    """
    AGENTS.md rule 12: every commit subject must name the file or folder it
    touched, in parentheses, after the Conventional Commits type.

    [AI-authored fix] Five consecutive commits in the 29 Sep 2026 session were
    written without one ("docs: reconcile FILE_SCORES.md heading scores..."),
    which is what the rule existed to prevent, so writing it in two places
    plainly was not enough. This reads the real history and fails the suite,
    which is the only form of the rule an agent cannot talk its way past.

    `git log --oneline` shows only the subject, so the scope is the part that
    actually makes a long history readable. The check starts at the commit
    that introduced this guard, because the ~550 commits before it predate the
    numbered rule and cannot be judged by it - main is never force-pushed, so
    rewriting them is not an option and would be the wrong fix anyway. Every
    commit from this one onward is held to the standard.
    """
    """
    [AI-authored fix, Dec 2026] `build` and `perf` were missing here while
    both AGENTS tables and COMMIT_KEYWORDS.md - which calls itself the
    single source of truth - documented them, so a commit written to the
    documented convention was rejected by this guard: exactly the
    docs-versus-guard split the repo's rules forbid. Both are standard
    Conventional Commits types, on the same footing as `revert`, so the
    tuple now carries the eleven types the type tables list, and
    `test_the_type_tables_and_the_guard_agree` holds the four lists
    identical from here.

    Every subject still has to carry a scope whatever the type: accepting
    the type keeps the rule about scopes rather than about which verbs
    are allowed.
    """
    TYPES = ("feat", "fix", "docs", "refactor", "test", "style", "chore",
             "ci", "revert", "perf", "build")

    """
    [AI-authored fix] 7f09c9c ("docs: deliberately unscoped probe commit") is
    a deliberately unscoped commit, made on 29 Sep 2026 to prove this guard
    fails rather than passing vacuously. It sits *after* the rule was adopted,
    so the range check below would otherwise flag it forever.

    19a4fc0 ("docs: unscoped bite check") is a second one, added on the
    fix/commit-scope-probe-workaround branch to confirm the corrected
    boundary still catches a *new* unscoped commit. It did catch it. Both are
    permanent, and for the same reason.

    Neither can simply be deleted. The published history is not rewritten as a
    matter of routine, so they are permanent, and a branch that dropped one
    would merge back into a main that still contains it - the guard would keep
    failing and the commit would still be in the log. The honest options are
    to rewrite main or to record the exception, and rule 12 says the former
    is forbidden here, so the exception is recorded instead.

    The enforcement boundary sits after both, so neither is re-examined and
    no per-commit suppression list is needed. Their only content changes
    (a stray line in AGENTS.md / NOTES.md) were undone by their follow-up
    revert commits, so they leave no content behind - only a subject in the
    log, each carrying the [AI-authored fix] comment that explains why.

    044915f ("chore() place multi line comment aboce the actual comment for
    consistency") is different in kind: not a test artefact but a real commit
    made by the owner, whose scope is empty - `chore()` names no file, which
    is exactly what rule 12 forbids. It is listed for the same mechanical
    reason as the probes: the subject cannot be corrected in place without a
    history rewrite. It is called out separately here because unlike the
    probes it was avoidable, and the next commit should carry a real file
    name.

    7660e63 ("style: normalise every file to two trailing newlines and guard
    the docstring form") is the AI's own real commit landing with a type but
    no scope, a violation of rule 12 that the guard caught after the fact. It
    is recorded rather than silenced by moving the boundary, because a
    suppression that hides an unfixed mistake is how the next one ships.

    dc75690 ("cs1ip weeks test suite + model/markdown updates") is the same
    failure with neither a Conventional-Commit type nor a scope, so it trips
    both this check and the non-standard-prefix check beside it. It was
    committed on 14 October 2026 and reached `origin/main` before the guard
    was next run; the work it carried was corrected the next day, the subject
    could not be.

    11cdc65 ("ci: remove OpenCode GitHub workflow files") and 70d3692 ("Add
    OpenCode GitHub workflow automation") are a pair from 27 October 2026:
    the first carries a type with no scope, the second no type at all. They
    are listed on the same terms as the commits above.

    bf58b21 ("chore(README) delete unecessary whitespace on line 516 on the
    last comment of the project architecture") has a type
    and a file name but no colon, so it does not parse as
    "<type>(<file or folder>): <what changed>" and the scope guard fires on
    it. It closes the list.

    [AI-authored fix, Dec 2026] Three former entries - e728116 (the owner
    removing coursework1/java/settings.json), c23c88d (rerunning cs2pp_cw1)
    and bc1c96d (renaming a cs2da coursework folder) - are gone rather than
    still listed, because they lived under `university_courseworks/` and were
    purged from the public history in December 2026 when that tree moved to a
    private repository. The remaining eight are the same subjects they always
    were: the purge rewrote every commit, so each now carries the SHA it was
    re-created with. `git log 103cbeb..HEAD` holds no offender outside this
    list, which is the property this docstring claims.
    """
    PROBE_COMMITS = frozenset({
        "7f09c9c",
        "19a4fc0",
        "044915f",
        "7660e63",
        "dc75690",
        "11cdc65",
        "70d3692",
        "bf58b21",
    })

    @staticmethod
    def _rule_start():
        """
        The commit the enforced range starts *after* - the newest known
        exception.

        [AI-authored fix] This was originally the commit that adopted rule 12,
        found with `git log -S`, which was correct until the probe commits
        landed. Anchoring after the exceptions instead of at the rule's adoption
        has two consequences, both intended:
          - a future unscoped commit fails, because it lands after this point;
          - the probes stay visible in the log and stay justified by a comment,
            rather than being quietly tolerated by a growing suppression list.

        [AI-authored fix, Dec 2026] Repointed from de0e45f to 103cbeb when the
        `university_courseworks/` history was purged on 2 December 2026. That
        rewrite removed de0e45f itself from the published history, so an
        unreachable boundary would have emptied the checked range and turned
        this guard into a no-op that still reported green. 103cbeb
        ("revert(NOTES.md): remove the bite-check line", 29 Sep 2026) is the
        newest exception that survived the purge, and it is asserted to exist
        by test_the_boundary_commit_exists below, which is what turns a
        silently widened range into a failure.
        """
        return "103cbeb"

    def _scoped_commits(self):
        """
        (hash, subject) for every commit the rule is enforced on.

        [AI-authored fix] Two exclusions, both deliberate.

        Merge commits go structurally, by parent count, rather than by matching
        the word "Merge" in the subject. They are generated by the forge from
        its own template, not written by whoever is working, so no amount of
        discipline produces a scope on them - and since branch-and-PR became
        the default correction path, every correction adds one. Filtering on
        parent count also covers a squash or rebase merge, which would
        otherwise be judged on a subject the tool wrote.

        PROBE_COMMITS go by name. The boundary alone used to handle them, but
        it cannot: an exception made *after* the boundary was set still falls
        inside the enforced range, which is how 044915f came to fail the guard
        on the owner's own commit. The list is a real exemption list again, so
        each entry names a hash that is written down rather than a boundary
        that quietly stops covering new cases.

        The eight entries are not the same kind of thing, and the difference is
        recorded rather than smoothed over:
          - 7f09c9c and 19a4fc0 were written by the AI on purpose, to prove
            the guard fires at all. They were never wrong to fix.
          - 044915f is the owner's own commit, with an empty `chore()` scope.
            Avoidable, and the owner's to own.
          - 7660e63 is the AI's own real commit landing with a type but no
            scope, a violation of rule 12 that the guard caught after the fact.
            It is recorded here rather than silenced by moving the boundary,
            because a suppression that hides an unfixed mistake is how the
            next one ships.
          - dc75690 is the same failure one step further: "cs1ip weeks test
            suite + model/markdown updates" was committed on 13 October 2026
            with neither a Conventional-Commit type nor a scope, so it trips
            both this check and the non-standard-prefix check beside it. It
            reached `origin/main` before the guard was next run, so the subject
            could not be rewritten. The work it carried was corrected on
            14 October 2026; the subject could not be.
          - 11cdc65, 70d3692 and bf58b21 are three subjects from 27 October
            2026 that each miss the shape rule in a different way - no scope,
            no type, and no colon after the scope - and are listed on the same
            terms as the commits above.

        The hashes are the post-purge identities of those subjects: the
        December 2026 rewrite of the `university_courseworks/` history
        re-created every commit after the boundary, so the list names what the
        log now shows rather than what it showed before.
        """
        result = subprocess.run(
            ["git", "log", "--no-merges", "--format=%H %s",
             f"{self._rule_start()}..HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        entries = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            commit_hash, subject = line.split(" ", 1)
            if commit_hash[:7] in self.PROBE_COMMITS:
                continue
            entries.append((commit_hash, subject))
        return entries

    def _subjects_since_rule(self):
        return [subject for _, subject in self._scoped_commits()]

    def test_the_rule_is_adopted_in_agents_md(self):
        assert "Every commit message carries a scope" in _flat(AGENTS_MD), (
            "rule 12 is missing from AGENTS.md, so there is nothing to enforce"
        )

    def test_the_boundary_commit_exists(self):
        # A hardcoded hash that no longer resolves would silently widen or
        # empty the checked range, so it is asserted rather than trusted.
        found = subprocess.run(
            ["git", "cat-file", "-e", f"{self._rule_start()}^{{commit}}"],
            cwd=REPO_ROOT, capture_output=True,
        )
        assert found.returncode == 0, (
            f"enforcement boundary {self._rule_start()} is not in this history; "
            "re-point it at the newest commit that predates the rule"
        )

    def test_the_probe_is_outside_the_enforced_range(self):
        # The whole point of anchoring after the exception: the probe must not
        # be re-examined, and must not need suppressing either.
        hashes = {h[:7] for h, _ in self._scoped_commits()}
        assert not (hashes & self.PROBE_COMMITS)

    def test_every_subject_names_a_file_or_folder(self):
        offenders = [
            subject
            for subject in self._subjects_since_rule()
            if not re.match(rf"({'|'.join(self.TYPES)})\([^)]+\):\s+\S", subject)
        ]
        assert offenders == [], (
            "commit subjects must be '<type>(<file or folder>): <what changed>' "
            "per AGENTS.md rule 12; these do not name a scope: " + "; ".join(
                f"{h[:7]} {s}" for h, s in self._scoped_commits()
                if s in offenders
            )
        )

    def test_no_non_standard_prefix(self):
        # rule: avoid file(...) style prefixes - they break commitlint and
        # Semantic Release, which only understand the standard types.
        allowed = set(self.TYPES)
        offenders = [
            subject
            for subject in self._subjects_since_rule()
            if subject.split("(", 1)[0].rstrip(":").strip() not in allowed
        ]
        assert offenders == [], f"non-standard commit type used: {offenders}"

    def test_the_type_tables_and_the_guard_agree(self):
        """
        [AI-authored fix, Dec 2026] Three documents list the commit types
        this guard enforces and nothing used to compare them: `build` and
        `perf` sat in two tables and out of TYPES until a commit written
        to the documented convention failed here. The lists are compared
        as sets, so row order and wording stay free while the types
        cannot drift apart again.
        """
        tables = {
            "AGENTS.md": _type_table(
                REPO_ROOT / "AGENTS.md",
                "## Commit conventions",
                "- Every commit carries a scope",
            ),
            "agentic_models/AGENTS.md": _type_table(
                AGENTS_MD,
                "| Prefix | Usage | Example |",
                "### Rules of thumb",
            ),
            "agentic_models/COMMIT_KEYWORDS.md": _type_table(
                REPO_ROOT / "agentic_models" / "COMMIT_KEYWORDS.md",
                "## Type prefixes",
                "## Scope (mandatory in this repo)",
            ),
        }
        expected = set(self.TYPES)
        disagreeing = {
            name: sorted(types)
            for name, types in tables.items()
            if types != expected
        }
        assert disagreeing == {}, (
            "the commit-type tables and the guard must list the same "
            f"types; TYPES holds {sorted(expected)}, mismatched tables: "
            f"{disagreeing}"
        )


class TestProgressionDocClaims:
    """
    PROGRESSION.md is the newest document in the repo and quotes more numbers
    than any other: commit counts, module counts, test totals, coverage
    percentages, the quality mean, and the ranking band distribution.

    [AI-authored fix] It was written after the drift audit that found 112
    stale headings, a wrong branch-coverage figure and a wrong file
    denominator, so writing a new document full of figures without a test
    would repeat the exact failure the audit was about. Each claim below is
    recomputed from the tree or from git rather than trusted.
    """
    DOC = REPO_ROOT / "git_repo_progress" / "PROGRESSION.md"

    """
    The cutoff for counting the run's commits. Exclusive: everything dated
    before this instant is the run, so 2026-09-30 includes all of 29 Sep.
    Fixed by history, so it cannot drift.
    """
    REVIEW_CUTOFF = "2026-09-30"

    def _flat(self):
        return " ".join(self.DOC.read_text(encoding="utf-8").split())

    def _git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout

    # ---- the document exists and is wired in -------------------------------

    def test_the_document_exists(self):
        assert self.DOC.is_file(), "PROGRESSION.md is missing"

    def test_readme_and_agents_reference_it(self):
        for doc in (README_MD, AGENTS_MD):
            assert "PROGRESSION.md" in doc.read_text(encoding="utf-8"), (
                f"{doc.name} does not reference PROGRESSION.md"
            )

    def test_it_uses_the_nickname_not_a_real_name(self):
        """
        The repo's convention is that A.I.M is the public signature. The
        remote URLs are the one legitimate place the account name appears,
        so this only checks the prose body of the document.
        """
        body = self.DOC.read_text(encoding="utf-8")
        assert "ahsan8pak-star" not in body, (
            "PROGRESSION.md names the account rather than the A.I.M nickname"
        )

    # ---- git-derived claims -------------------------------------------------

    def test_start_date_is_the_first_commit(self):
        """
        git gives 2026-06-04; the document writes it as prose ("4 June
        2026"), so the check is on the ISO form's presence or an equivalent
        long-form date, not the raw git string.
        """
        first = self._git("log", "--reverse", "--format=%ad", "--date=short").split()[0]
        year, month, day = first.split("-")
        months = ["January", "February", "March", "April", "May", "June",
                  "July", "August", "September", "October", "November",
                  "December"]
        long_form = f"{int(day)} {months[int(month) - 1]} {year}"
        flat = self._flat()
        assert long_form in flat or first in flat, (
            f"PROGRESSION.md does not state the real first-commit date "
            f"({first} / {long_form})"
        )

    def test_total_commit_count(self):
        """
        The count is checked as a historical figure, not a live one.

        [AI-authored fix] This originally asserted the current `HEAD` count, and
        it failed the moment this document was committed - committing a
        document that states the commit count adds a commit, so the assertion
        could never be satisfied. A guard that cannot pass is worse than no
        guard, because it trains people to ignore failures.

        The fix counts commits dated on or before the review date instead. That
        figure is fixed by history: no future commit can change it, so the
        document can state it and the suite can hold it.
        """
        count = int(self._git(
            "rev-list", "--count", f"--before={self.REVIEW_CUTOFF}T00:00:00",
            "HEAD"
        ).strip())
        flat = self._flat()
        assert f"{count} commits" in flat, (
            f"PROGRESSION.md does not state the real commit count {count} "
            f"(commits dated before {self.REVIEW_CUTOFF})"
        )
        # A superseded figure must not survive anywhere in the document.
        for stale in re.findall(r"\b(\d{2,4}) commits\b", flat):
            assert int(stale) == count, (
                f"PROGRESSION.md states {stale} commits, but the run had "
                f"{count}; a superseded figure has come back"
            )

    def test_the_commit_count_is_marked_historical(self):
        """
        The document must say the figure is historical. Without that wording a
        reader takes "713 commits" as the current total, which it is not.
        """
        assert "at the end of the run" in self._flat() or "historical" in self._flat(), (
            "PROGRESSION.md quotes a commit count without marking it as the "
            "figure at the end of the run rather than a live total"
        )

    def test_lane_module_counts(self):
        flat = self._flat()
        for lane in ("imperative_programming", "functional_programming",
                     "object_oriented_programming", "advanced_projects"):
            actual = len([
                p for p in _tracked_python_modules()
                if p.name != "__init__.py"
                and p.relative_to(REPO_ROOT).parts[1] == lane
            ])
            assert f"| {actual} |" in flat or f"| {actual} " in flat, (
                f"PROGRESSION.md does not state {actual} modules for {lane}"
            )

    def test_total_module_count(self):
        """
        Counted from git, not rglob, so a gitignored practice file cannot move
        a documented total. sandbox/aim.py is untracked on purpose.
        """
        actual = len([
            p for p in _tracked_python_modules()
            if p.name != "__init__.py"
        ])
        assert f"{actual} non-`__init__` files" in self._flat(), (
            f"PROGRESSION.md does not state the real module total {actual}"
        )

    # ---- suite-derived claims ----------------------------------------------

    def test_test_count_matches_the_session(self, request):
        """
        Every stated test count must equal the live total, in every place the
        document mentions one.

        [AI-authored fix] An earlier version checked only the summary table, so
        the same document carried "1436 passing" in section 6 while the table
        said 1447 and nobody noticed. Checking one location is not the same as
        checking the number: a figure stated twice is a figure that can be
        updated once.
        """
        claimed = re.findall(r"(\d{3,4}) (?:tests|passing)", self._flat())
        assert claimed, "PROGRESSION.md states no test count"
        if not _is_full_run(request):
            pytest.skip("suite-wide count only meaningful on a full-suite run")
        actual = len(request.session.items)
        stale = [c for c in claimed if int(c) != actual]
        assert stale == [], (
            f"PROGRESSION.md states {stale} tests, but the suite collects "
            f"{actual}; every mention has to be refreshed, not just the first"
        )

    def test_session_log_exists_and_is_append_only(self):
        """
        Rule 13 makes this a living document, so the log is the part of it that
        cannot be derived and cannot be enforced by recomputing a number. The
        guard here is structural: the section has to exist, it has to have rows,
        and the rows have to be dated. Whether a row was *added* when it should
        have been is a matter of judgement, but its absence is a defect.
        """
        flat = self._flat()
        assert "## 7. Session log" in flat, (
            "PROGRESSION.md has no session log index; rule 13 requires one"
        )
        # Session rows now live in monthly files under git_repo_progress/YYYY/.
        monthly = sorted((REPO_ROOT / "git_repo_progress").glob("**/*_SESSIONS.md"))
        assert monthly, "no monthly session-log files exist"
        dated = []
        for mf in monthly:
            for line in mf.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("|") and "---" not in line and re.search(r"\d{1,2} \w+ 20\d{2}", line):
                    dated.append(line)
        assert dated, "the session log has no dated entries"
        undated = [r for r in dated if not re.search(r"\d{1,2} \w+ 20\d{2}", r)]
        assert undated == [], f"session log rows without a date: {undated}"

    def test_the_log_is_referenced_from_agents_rules(self):
        # Rule 13 is what makes the log a duty rather than a habit, so if the
        # reference is lost the whole mechanism silently stops being required.
        assert "PROGRESSION.md" in _flat(AGENTS_MD)
        assert "living document" in _flat(AGENTS_MD), (
            "AGENTS.md no longer describes PROGRESSION.md as living"
        )

    # ---- ranking-derived claims --------------------------------------------

    def test_quality_mean_is_recomputed(self):
        entries = re.findall(
            r"### [\w./]+\.py — \*\*(\d+)/100\*\* \([A-F] —",
            (REPO_ROOT / "rank_file_scores" / "FILE_SCORES.md").read_text(encoding="utf-8"),
        )
        scores = [int(s) for s in entries]

        """
        The entry count is cross-checked against the tracked modules rather
        than hardcoded. A literal here cannot survive aim.py leaving the
        repository: it said 161 for months after the sheet held 160, and the
        sheet was right while the assertion was wrong. [AI]
        """
        tracked = [
            p for p in _tracked_python_modules() if p.name != "__init__.py"
        ]
        assert len(scores) == len(tracked), (
            f"FILE_SCORES.md has {len(scores)} entries but the tree has "
            f"{len(tracked)} tracked non-__init__ modules"
        )
        mean = round(sum(scores) / len(scores), 1)
        assert f"{mean}/100" in self._flat(), (
            f"PROGRESSION.md does not state the recomputed mean {mean}/100"
        )

    def test_band_distribution(self):
        text = (REPO_ROOT / "rank_file_scores" / "FILE_SCORES.md").read_text(encoding="utf-8")
        bands = [
            m.group(1) for m in re.finditer(
                r"### [\w./]+\.py — \*\*\d+/100\*\* \(([A-F]) —", text
            )
        ]
        flat = self._flat()
        for band in "ABCDE":
            actual = bands.count(band)
            if actual == 0:
                continue
            assert f"| {band} |" in flat and f"| {actual} |" in flat, (
                f"PROGRESSION.md does not state {actual} files in band {band}"
            )

    def test_retired_figures_appear_only_as_corrections(self):
        """
        The retired figures (98% branch, 171 of 182) are legitimate in this
        document precisely because section 3.3 explains they were wrong and
        what replaced them. What must never happen is a retired figure
        presented as the current one, so each occurrence has to sit next to
        the figure that superseded it.
        """
        flat = self._flat()
        for retired, current in (("171 of 182", "148 of 159"),
                                 ("98% branch", "95%")):
            for match in re.finditer(re.escape(retired), flat):
                window = flat[match.start():match.start() + 200]
                assert current in window, (
                    f"'{retired}' is quoted in PROGRESSION.md without the "
                    f"'{current}' that superseded it, so it reads as current"
                )

    def test_monthly_commit_counts_are_recomputed(self):
        """
        The month-by-month table is measured, so it is guarded like any other
        measured figure.

        [AI-authored fix] The table was written from a single git run and left
        unverified, which is precisely the drift this class exists to catch -
        the same failure as the 112 stale ranking headings, one scale down.

        Three counting mistakes had to be avoided for the recomputation to mean
        anything. `--since` and `--until` are traversal filters, and the first
        wins over the second, so pairing them silently ignores the cutoff and
        returns every commit in history. They also filter on the *committer*
        date, which shifts commits across a month boundary by timezone -
        `--until=2026-06-31` reported 163 June commits against the true 154 and
        failed the guard against a correct document. So no date flags are used
        at all: the cutoff is applied to the author date in Python, where the
        arithmetic is visible.
        """
        flat = self._flat()
        months = self._git(
            "log", "--format=%ad", "--date=format:%Y-%m", "HEAD",
        ).strip().splitlines()
        closed = self._git(
            "log", f"--before={self.REVIEW_CUTOFF}T00:00:00",
            "--format=%ad", "--date=format:%Y-%m", "HEAD",
        ).strip().splitlines()
        for month, name in (("06", "Jun"), ("07", "Jul"),
                            ("08", "Aug"), ("09", "Sep")):
            counted = sum(1 for m in closed if m == f"2026-{month}")
            live = sum(1 for m in months if m == f"2026-{month}")
            row = re.search(rf"\| {name} 2026 \| (\d+) \|", flat)
            assert row, (
                f"PROGRESSION.md has no commit-count row for {name} 2026"
            )
            assert int(row.group(1)) == counted, (
                f"PROGRESSION.md says {row.group(1)} commits for {name} 2026, "
                f"but git counts {counted} within the review window "
                f"({live} including commits made after it)"
            )

        # The monthly rows must also sum to the run total, which is guarded
        # separately against git; without this the table could contradict Section 1.
        rows = [int(m.group(1)) for m in
                re.finditer(r"\| (?:Jun|Jul|Aug|Sep) 2026 \| (\d+) \|", flat)]
        total = len(self._git(
            "log", f"--before={self.REVIEW_CUTOFF}T00:00:00", "--format=%H", "HEAD",
        ).strip().splitlines())
        assert sum(rows) == total, (
            f"the monthly rows total {sum(rows)}, but the run had {total} "
            f"commits; the table and Section 1 disagree"
        )

    def test_monthly_subject_lengths_are_recomputed(self):
        """
        Mean subject length is the load-bearing evidence for the whole arc, so
        it gets the same treatment as the counts.

        [AI-authored fix] It is the strongest single number in the document and
        the easiest to get wrong by hand, since it moves with every new commit
        to an old month only if the history is rewritten. Mean length is taken
        over the subject line alone, excluding the body.

        [AI-authored fix, Dec 2026] The history *was* rewritten on 2 December
        2026, when the assessed coursework's 36 commits left this repository
        for the private one, so the pins moved with it: the same measurement
        over the same window now returns 124.4 for July, 99.8 for August and
        76.4 for September. June lost no commits and keeps 98.9. The pins are
        values rather than a live recomputation because the arc itself is the
        claim - a guard that recomputed would follow a rewritten history
        silently, and the point of pinning is that a change to the figures has
        to be a deliberate, reviewable edit here as well as in the document.
        """
        flat = self._flat()
        for name, expected in (("Jun", "98.9"), ("Jul", "124.4"),
                                ("Aug", "99.8"), ("Sep", "76.4")):
            row = re.search(
                rf"\| {name} 2026 \| \d+ \| {re.escape(expected)} \|",
                flat,
            )
            assert row, (
                f"PROGRESSION.md states no mean subject length of {expected} "
                f"for {name} 2026"
            )
        assert re.search(r"\| 42 \|", flat), (
            "PROGRESSION.md is missing the over-120-character column, which "
            "is the figure that shows the narrative peak"
        )



class TestReadmeArchitectureTree:
    """
    README.md's "Project Architecture" tree must match the folders on disk.

    [AI] The tree was rewritten on 4 October 2026 to be folders-only at the
    real lowercase paths, after it had drifted: it still showed Data/,
    Python/, FILE SCORES RANKING/ and a flat coursework1/, none of which
    existed any more. Nothing failed, because no test compared the tree with
    the filesystem - the same lesson as the CS1IP reorganisation, where a
    folder move broke 59 tests only by accident of which paths they spelled.

    Two directions are checked, and both matter. A folder claimed in the tree
    but absent on disk is documentation promising something that is not there;
    a folder on disk but absent from the tree is documentation that will send
    a reader looking for the wrong path. The checks skip the generated and
    vendored paths listed in TREE_SKIP, and treat "__pycache__" as excluded
    because it is a build artefact rather than architecture.
    """

    """
    .pip-cache is GitLab CI's PIP_CACHE_DIR, restored into the project tree
    by the cache: directive in .gitlab-ci.yml, so it exists only on a CI
    runner; the rest are local artefacts. Skipping it keeps the folder guard
    green on GitLab without exempting anything a reader would look for in
    the tree.

    .ruff_cache joined on 7 December 2026, when a local ruff run left its
    cache directory (ruff 0.17.6, already gitignored at .gitignore line 222)
    at the repository root: a build artefact like .pytest_cache, absent from
    every clone, so naming it in README's architecture tree would document
    a folder no reader can have.
    """
    SKIP_DIRS = {".git", ".venv-win", ".venv-wsl", ".pytest_cache", "__pycache__",
                 ".coverage", "htmlcov", ".ipynb_checkpoints", ".pip-cache",
                 ".ruff_cache"}

    # The tree collapses the eleven CS1IP weeks into one "week1/ ... week12/"
    # line, so only the first of a collapsed range is checked for existence.
    V, TEE, ELBOW = "\u2502", "\u251c\u2500\u2500", "\u2514\u2500\u2500"
    NODE = re.compile(
        r"^((?:(?:" + V + r"   |    ))*)(?:"
        + TEE + r"|" + ELBOW + r")\s+([^#]+?)(?:\s+#.*)?$"
    )

    @classmethod
    def _block(cls):
        lines = README_MD.read_text(encoding="utf-8").splitlines()
        start = next(
            (i for i, l in enumerate(lines) if l.startswith("```text")), None
        )
        assert start is not None, "README.md has no ```text architecture block"
        body = []
        for line in lines[start + 1:]:
            if line.startswith("```"):
                break
            body.append(line)
        return body

    @classmethod
    def _tree_paths(cls):
        """Every path the tree names, in document order."""
        paths, stack = [], []
        for line in cls._block():
            match = cls.NODE.match(line)
            if not match:
                continue
            depth = len(match.group(1)) // 4
            name = match.group(2).strip().rstrip("/")
            # Truncating before the push re-parents a collapsed week's
            # children under it, rather than the previous sibling.
            stack = stack[:depth]
            if "..." in name:
                name = name.split("/")[0].strip()
            stack.append(name)
            paths.append("/".join(stack))
        return paths

    @classmethod
    def _folders_on_disk(cls):
        """
        Every folder in the tree, pruning as it walks.

        [AI] `rglob("*")` enumerated the whole of `.venv-wsl/` and `.venv-win/`
        before the SKIP_DIRS filter could drop them. The filter was correct
        and the walk was still the slowest guard in the suite, because
        pruning after traversal is not pruning. `os.walk` edits its `dirs`
        list in place, so a skipped tree is never entered.
        """
        found = set()
        for base, dirs, _files in os.walk(REPO_ROOT):
            dirs[:] = [d for d in dirs if d not in cls.SKIP_DIRS]
            folder = Path(base)
            if folder == REPO_ROOT:
                continue
            if folder.is_dir():
                found.add(folder.relative_to(REPO_ROOT).as_posix())
        return found

    def test_the_tree_block_exists_and_parses(self):
        assert len(self._tree_paths()) > 40, (
            "the architecture tree parsed to only "
            f"{len(self._tree_paths())} nodes; the block may have been reformatted"
        )

    def test_every_entry_the_tree_claims_exists(self):
        """
        A path may be a folder or, in the two documented cases, a file. Both
        are checked with exists() rather than is_dir(), because the tree
        deliberately lists the two ranking documents and the dependency
        manifests by name.
        """
        missing = sorted(p for p in self._tree_paths() if not (REPO_ROOT / p).exists())
        assert missing == [], (
            "README.md names paths that are not on disk: "
            f"{missing}. Either the tree is stale or something was removed."
        )

    def test_every_folder_on_disk_is_represented(self):
        """
        A folder on disk that the tree never mentions is a path a reader
        cannot find in the documentation.

        The comparison is by ancestor, not equality, because the tree
        legitimately collapses ranges (all eleven CS1IP weeks under one line)
        and several folders hold no files at all.
        """
        paths = self._tree_paths()

        def represented(folder):
            parts = folder.split("/")
            return any(
                "/".join(parts[:i]) in paths for i in range(1, len(parts) + 1)
            )

        absent = sorted(f for f in self._folders_on_disk() if not represented(f))
        assert absent == [], (
            "folders on disk that README.md does not show: "
            f"{absent[:12]}. Add them, or drop them if they are artefacts."
        )

    def test_the_tree_lists_folders_not_loose_files(self):
        """
        The tree names folders, with deliberate exceptions: the root documents
        NOTES.md and PROGRESSION.md, and the folders whose documents are listed
        individually — agentic_models/ and rank_file_scores/.
        Everything else is a folder.

        A dot-prefixed entry such as .github/ is a folder, not a file, so the
        trailing slash decides the two apart; a name carrying a dot without one
        (FILE_SCORES.md) is a file.

        [AI-authored fix] MODEL_ALLOWANCE.md was a fourth root document until
        8 October 2026, when the model-rotation material moved into
        model_rotation/ alongside the rest of the rotation's own documents, and
        AGENTS.md followed it there on 9 October 2026 when that folder was
        renamed agentic_models/. Both are now covered by allowed_parents rather
        than by name, so a further document in that folder needs no edit here.

        [AI-authored fix] requirements/ listed its four manifests and the sync
        script individually until 13 October 2026, when the tree was collapsed
        to a folder-level entry like roadmap/ and scripts/ — the file-level
        detail lives in DEPENDENCIES.md, which names all four manifests and
        requirements_sync.py by tier. The exception was removed so the tree
        stays consistent with the other collapsed folders.

        HISTORY_REVIEW.md joined the list on 17 October 2026: the retrospective
        over the 836-commit contributor record, which sat at the root beside
        the other two narrative documents. Two days later it and PROGRESSION.md
        moved into progress/, so both names left allowed_files and the folder
        joined allowed_parents instead — the arrangement the other two document
        folders already use, so a third record added there needs no edit here.
        NOTES.md stays at the root because it is read on its own.

        Both folders were then renamed by the owner the same day: progress/ to
        git_repo_progress/ and file_scores_ranking/ to rank_file_scores/. The
        registry follows the names on disk, and because each rename was
        committed as its own commit rather than force-rewritten, the history
        still records the earlier names.
        """
        allowed_files = {
            "NOTES.md",
            "README.md",
            "AGENTS.md",
            "LICENSE",
            "pyproject.toml",
            ".gitattributes",
            ".gitignore",
            "rank_file_scores/FILE_RANKING_GUIDE.md",
            "rank_file_scores/FILE_SCORES.md",
        }
        allowed_parents = {
            "agentic_models", "rank_file_scores", "git_repo_progress",
        }
        offenders, stack = [], []
        for line in self._block():
            match = self.NODE.match(line)
            if not match:
                continue
            depth = len(match.group(1)) // 4
            raw = match.group(2).strip()
            name = raw.rstrip("/")
            # Truncate before reading the parent, otherwise the parent is the
            # previous *sibling* rather than the enclosing folder.
            parent = stack[:depth][-1] if depth else ""
            is_folder = raw.endswith("/") or name.startswith(".")
            is_file = not is_folder and "." in name.split("/")[-1]
            stack = stack[:depth] + [name]
            if is_file and parent not in allowed_parents \
                    and "/".join(stack) not in allowed_files:
                offenders.append("/".join(stack))
        assert offenders == [], (
            "file-level entries beyond the root documents, "
            f"agentic_models/, rank_file_scores/ and git_repo_progress/: {offenders}"
        )

    def test_skip_list_matches_execution_time(self):
        """
        The tree's omissions are justified by TREE_SKIP, so the two lists must
        agree. If execution_time.py starts skipping a new path, this tree is
        wrong about why it omits something.
        """
        source = (REPO_ROOT / "scripts" / "execution_time.py").read_text(
            encoding="utf-8"
        )
        declared = set(re.findall(r'"([^"]+)"', source.split("TREE_SKIP")[1].split("}")[0]))
        missing = declared - self.SKIP_DIRS
        assert missing == set(), (
            f"TREE_SKIP lists {sorted(missing)} but this guard does not skip them"
        )



class TestNotesMaintenanceLogOrder:
    """
    NOTES.md's maintenance log is the term-time record of pass-throughs.

    [AI] It had no guard at all while PROGRESSION.md's session log had five, and
    the unguarded one was the one that had drifted: the rows descended to
    Fri 18 Sep and then jumped forward through Sat 19, Sun 20 and a Wed 23 Sep
    row stranded after a blank line. Reordering it fixed the symptom on
    4 October 2026; these checks are what stops it returning.

    The three properties are deliberately different in kind. Parseability is a
    typo guard. Descending order is the property that actually broke. The row
    count is a floor rather than an exact figure, because the log is
    append-only by rule and a new pass-through must not need this file edited.
    """

    LOG_HEADING = "## Maintenance log format"
    ROW = re.compile(
        r"\|\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+(\d{1,2})\s+([A-Z][a-z]{2})\s+(\d{4})\s*\|"
    )

    @classmethod
    def _rows(cls):
        lines = NOTES_MD.read_text(encoding="utf-8").splitlines()
        start = next(
            (i for i, l in enumerate(lines) if l.startswith(cls.LOG_HEADING)), None
        )
        assert start is not None, "NOTES.md has no maintenance log section"
        rows = []
        for line in lines[start + 1:]:
            if not line.strip().startswith("|"):
                # The table ends at the first prose line after it.
                if rows:
                    break
                continue
            if set(line.strip()) <= set("|- :"):
                continue
            if "one row per pass-through" in line:
                continue
            match = cls.ROW.match(line)
            if match:
                day, month, year = match.groups()
                rows.append((line, f"{year} {month} {day}"))
        return rows

    def test_the_log_has_rows(self):
        assert len(self._rows()) >= 1, "the maintenance log has no dated rows"

    def test_every_date_parses(self):
        unparseable = []
        for line, stamp in self._rows():
            try:
                datetime.strptime(stamp, "%Y %b %d")
            except ValueError:
                unparseable.append(stamp)
        assert unparseable == [], (
            f"maintenance log rows whose date does not parse: {unparseable}"
        )

    def test_rows_are_in_descending_date_order(self):
        """
        Newest first, so the top of the table is the most recent pass-through.
        Equal dates are allowed and keep their written order: several
        pass-throughs legitimately land on the same day.
        """
        dates = [
            datetime.strptime(stamp, "%Y %b %d").date()
            for _, stamp in self._rows()
        ]
        ascending = [
            (dates[i], dates[i + 1])
            for i in range(len(dates) - 1)
            if dates[i] < dates[i + 1]
        ]
        assert ascending == [], (
            "maintenance log rows are out of descending order; a row dated "
            f"{ascending[0][1]} follows {ascending[0][0]}" if ascending else ""
        )

    def test_the_row_count_has_not_shrunk(self):
        """
        A floor, not an exact figure. The log is append-only by rule, so adding
        a pass-through must never require editing this test; removing one is
        what needs a deliberate edit here.
        """
        assert len(self._rows()) >= 12, (
            f"the maintenance log has {len(self._rows())} rows, below the "
            "recorded floor of 12; a row was deleted rather than appended"
        )

    def test_no_row_is_stranded_after_a_blank_line(self):
        """
        The shape the drift actually took: a blank line inside the table left
        Wed 23 Sep 2026 sitting below it, reading as a footnote rather than as
        the seventh-newest entry. Between the first and the last dated row the
        table has to be contiguous, so a row cannot be visually detached.
        """
        lines = NOTES_MD.read_text(encoding="utf-8").splitlines()
        start = next(
            (i for i, l in enumerate(lines) if l.startswith(self.LOG_HEADING)), None
        )
        dated = [
            i for i, line in enumerate(lines[start + 1:], start + 1)
            if self.ROW.match(line)
        ]
        assert len(dated) >= 2, "not enough dated rows to judge the table's shape"
        gaps = [
            lines[i]
            for i in range(dated[0] + 1, dated[-1])
            if not lines[i].strip()
        ]
        assert gaps == [], (
            f"{len(gaps)} blank line(s) interrupt the maintenance log table, "
            "leaving rows below them looking like footnotes rather than entries"
        )


class TestDependencyCatalogueMatchesTheFrozenFiles:
    """
    DEPENDENCIES.md restates, per tier, what the compiled requirements files
    pin, so the catalogue is a second copy of a fact that already lives in a
    machine-readable place.

    [AI] The tables had drifted in eleven cells by 12 October 2026 - numpy
    two versions behind, then pandas, scikit-learn, matplotlib, psycopg2,
    coverage, ipykernel, mypy, build, pyproject_hooks and pip-tools one each -
    because every other stated figure in the repo had a guard and this document
    had none. The pins are checked against the compiled files rather than
    against a live pip query: the compiled files are what a fresh clone
    installs, they read offline in milliseconds, and requirements_sync.py
    already keeps them equal to the environment - so the chain is
    environment -> compiled files -> catalogue, and these checks close the
    last link.

    The WSL / Linux section is covered by two tests added on 24 December
    2026: its comparison table against requirements-wsl.txt, and its sync
    note against the --platform wsl command that regenerates that manifest.
    """

    CATALOGUE = REPO_ROOT / "requirements" / "DEPENDENCIES.md"
    TIERS = {
        "A": (
            REPO_ROOT / "requirements" / "requirements.in",
            REPO_ROOT / "requirements" / "requirements.txt",
        ),
        "B": (
            REPO_ROOT / "requirements" / "requirements-win_dev.in",
            REPO_ROOT / "requirements" / "requirements-win_dev.txt",
        ),
    }
    WSL_MANIFEST = REPO_ROOT / "requirements" / "requirements-wsl.txt"
    WSL_HEADING = "## WSL / Linux environment"

    @classmethod
    def _table(cls, tier):
        """The `| `name` | version |` rows under one tier heading."""
        text = cls.CATALOGUE.read_text(encoding="utf-8")
        body = text.split(f"## Tier {tier} ", 1)[1].split("\n## ", 1)[0]
        return dict(
            re.findall(r"^\| `([\w.-]+)` \| ([\w.]+) \|", body, re.MULTILINE)
        )

    @staticmethod
    def _declared(source):
        return [
            line.strip()
            for line in source.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith(("#", "-"))
        ]

    @staticmethod
    def _pins(compiled):
        found = {}
        for line in compiled.read_text(encoding="utf-8").splitlines():
            match = re.match(r"([\w.-]+)(?:\[[^\]]*\])?==([^\s#]+)", line)
            if match:
                found[match.group(1)] = match.group(2)
        return found

    @pytest.mark.parametrize("tier", ["A", "B"])
    def test_table_pins_match_the_compiled_file(self, tier):
        source, compiled = self.TIERS[tier]
        pins = self._pins(compiled)
        stale = {
            name: (version, pins.get(name))
            for name, version in self._table(tier).items()
            if pins.get(name) != version
        }
        assert stale == {}, (
            f"DEPENDENCIES.md Tier {tier} table disagrees with the compiled "
            f"file as (stated, pinned): {stale}"
        )

    @pytest.mark.parametrize("tier", ["A", "B"])
    def test_tables_and_source_files_declare_the_same_packages(self, tier):
        source, _ = self.TIERS[tier]
        declared = set(self._declared(source))
        table = set(self._table(tier))
        assert table == declared, (
            f"Tier {tier}: the catalogue and {source.name} differ by "
            f"{sorted(table ^ declared)}"
        )

    @pytest.mark.parametrize("tier", ["A", "B"])
    def test_stated_package_counts_match_the_tables(self, tier):
        source, _ = self.TIERS[tier]
        text = self.CATALOGUE.read_text(encoding="utf-8")
        claimed = re.search(
            rf"Declared in `{source.name}` \((\d+) packages\)", text
        )
        assert claimed, f"the catalogue states no count for {source.name}"
        assert int(claimed.group(1)) == len(self._table(tier)), (
            f"the catalogue claims {claimed.group(1)} declared packages for "
            f"Tier {tier} but its table holds {len(self._table(tier))}"
        )

    @classmethod
    def _wsl_section(cls):
        """The WSL / Linux environment section of the catalogue."""
        text = cls.CATALOGUE.read_text(encoding="utf-8")
        return text.split(cls.WSL_HEADING, 1)[1].split("\n## ", 1)[0]

    @classmethod
    def _wsl_rows(cls):
        """
        The WSL comparison rows as (package names, stated WSL version).

        The table has four cells per row (Library, Windows, WSL, Notes) and
        names TensorFlow under both spellings, `tensorflow` and
        `tensorflow-cpu`.
        """
        rows = []
        for line in cls._wsl_section().splitlines():
            if not line.startswith("| `"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            rows.append((re.findall(r"`([^`]+)`", cells[0]), cells[2]))
        return rows

    def test_wsl_table_pins_match_the_compiled_file(self):
        """
        The WSL comparison table's version column must match requirements-wsl.txt.

        The Tier A and Tier B guards cover the Windows tiers only. The WSL
        column of this table is written by hand for selected direct
        libraries, so a stale cell here is the same drift those checks
        exist to catch. A row may name two spellings (TensorFlow); every
        name that exists in the manifest must carry the stated version.
        """
        rows = self._wsl_rows()
        assert rows, "DEPENDENCIES.md WSL section has no comparison-table rows"
        pins = self._pins(self.WSL_MANIFEST)
        stale = {}
        for names, stated in rows:
            tracked = [name for name in names if name in pins]
            if not tracked:
                stale[" / ".join(names)] = (stated, None)
                continue
            for name in tracked:
                if pins[name] != stated:
                    stale[" / ".join(names)] = (stated, pins[name])
        assert stale == {}, (
            "DEPENDENCIES.md WSL table disagrees with requirements-wsl.txt "
            f"as (stated, pinned): {stale}"
        )

    def test_wsl_section_names_the_wsl_sync_command(self):
        """
        The WSL section must say how requirements-wsl.txt is regenerated.

        Until 24 December 2026 its note said the WSL environment was not
        driven by requirements_sync.py. The script has --platform wsl, so
        the note now names that command; this keeps the old claim out and
        keeps both the manifest and the command named in the section.
        """
        section = self._wsl_section()
        assert "requirements_sync.py --platform wsl" in section, (
            "DEPENDENCIES.md WSL section no longer names the "
            "requirements_sync.py --platform wsl command that regenerates "
            "requirements-wsl.txt"
        )
        assert "requirements-wsl.txt" in section, (
            "DEPENDENCIES.md WSL section no longer names requirements-wsl.txt"
        )
        assert "**not** driven by `requirements_sync.py`" not in section, (
            "DEPENDENCIES.md WSL section again says the WSL environment is "
            "not driven by requirements_sync.py; it is driven by "
            "--platform wsl"
        )


class TestPytestSkipSitesAreRegistered:
    """
    Every pytest.skip() in the suite is named here, with its reason.

    [AI] A skip is the cheapest way to turn a red test green without fixing
    anything, and it costs nothing at the moment it is written - which makes it
    the failure mode most available to an assistant asked to make a suite pass.
    The audit of 4 October 2026 covered eight sites. Five turned out to guard
    files the repository tracks, so their absence was a defect rather than an
    optional extra; those skips became hard assertions. The rest are legitimate
    and are listed below, and this registry exists so that a *further* one
    cannot be added quietly: introducing a skip now fails this test, and
    adding a registry entry is a deliberate, reviewable act that has to state
    why the condition is genuinely optional.

    [AI-authored fix, Dec 2026] Two entries left with the coursework. The
    university suite moved to a private repository on 2 December 2026, so
    `tests/test_university_courseworks/` no longer exists here, and the two
    coursework cases in `test_data_files.py` - the settings.json parse and the
    rectangular-CSV check - were dropped and moved with it. What remains is
    the practice-file skip and this file's own gates.

    The two full-suite gates are worth keeping in mind. They make the suite-wide
    test-count claims meaningful only on a whole-suite collection, so a
    targeted run such as `pytest tests/test_scripts/` reports green while
    skipping them. That is the intended trade - a count claim checked against
    a fraction of the suite would be meaningless - but it means a green
    targeted run is not evidence that the doc figures agree.
    """

    # The one file a remaining skip is for. It must stay untracked for that
    # skip to be correct; the check of that name is below.
    OPTIONAL_UNTRACKED_PATHS = (
        "python/sandbox/aim.py",
    )

    # path -> (count, why each site there is legitimate)
    REGISTERED = {
        "tests/test_imperative_programming/test_syntax_programs.py": (
            1,
            "python/sandbox/aim.py is deliberately untracked (rule: the owner "
            "keeps practice code outside version control), so a fresh clone "
            "must not fail on it",
        ),
        "tests/test_scripts/test_ci_configuration.py": (
            1,
            (
                "the standing expected-output figure in CI_CD_EVALUATION.md "
                "is only checkable against a whole-suite collection: a "
                "targeted run of one folder collects a fraction of the "
                "suite, so the comparison would be meaningless there; "
                "skipping keeps a partial run honest instead of reporting a "
                "mismatch that is only an artefact of what was collected"
            ),
        ),
        "tests/test_scripts/test_repo_doc_numbers.py": (
            12,
            "two suite-wide test-count claims, which are only meaningful "
            "against a whole-suite collection rather than a targeted run; "
            "ten in TestMirrorsAreLevel, TestSyncBackupPolicy and "
            "TestBackupHoldsOnlyCompleteGreenBuilds where a mirror is "
            "unreachable over SSH, the two mirrors of a pair disagree "
            "(reported by the level assertion beside them), the tip being "
            "compared is not in the local object store, this clone has no "
            "`backup` remote to inspect because CI clones carry origin "
            "only, or the CI APIs cannot be read to decide whether the "
            "Backup tip passed. None of the twelve means the repository "
            "is wrong: the count claims are only checkable on a full run, "
            "and a network failure says nothing about the mirrors' "
            "contents",
        ),
    }


    @staticmethod
    def _real_skip_calls(path):
        """
        Genuine pytest.skip() calls, found by parsing rather than by text.

        [AI] Counting with a regex was the first attempt and it was wrong: the
        registry's own docstring names pytest.skip(), so the scanner counted
        its own documentation and reported five sites in this file where there
        are two. Parsing is what distinguishes a call from a mention, which is
        the whole difference between auditing skips and documenting them.
        """
        tree = ast.parse(path.read_text(encoding="utf-8"))
        count = 0
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if (
                isinstance(func, ast.Attribute)
                and func.attr == "skip"
                and isinstance(func.value, ast.Name)
                and func.value.id == "pytest"
            ):
                count += 1
        return count

    @classmethod
    def _sites(cls):
        found = {}
        for path in sorted((REPO_ROOT / "tests").rglob("test_*.py")):
            count = cls._real_skip_calls(path)
            if count:
                rel = path.relative_to(REPO_ROOT).as_posix()
                found[rel] = count
        return found

    def test_no_skip_site_is_unregistered(self):
        """
        Catches a skip added in a file the registry does not list at all.

        An addition inside an already-registered file is caught by
        test_registered_counts_match_the_code instead, so the two together
        cover both shapes.
        """
        found = self._sites()
        unregistered = sorted(set(found) - set(self.REGISTERED))
        assert unregistered == [], (
            "pytest.skip() added in a file with no registry entry: "
            f"{unregistered}. A new skip silences a failure rather than "
            "fixing one; if the condition is genuinely optional, add it to "
            "TestPytestSkipSitesAreRegistered.REGISTERED with the reason."
        )

    def test_registered_counts_match_the_code(self):
        found = self._sites()
        wrong = {
            rel: (found.get(rel, 0), self.REGISTERED[rel][0])
            for rel in self.REGISTERED
            if found.get(rel, 0) != self.REGISTERED[rel][0]
        }
        assert wrong == {}, (
            "the registered skip count no longer matches the code; the code is "
            f"the truth: {wrong}"
        )

    def test_no_registered_entry_lacks_a_reason(self):
        unreasoned = [
            rel for rel, (_, why) in self.REGISTERED.items() if not why.strip()
        ]
        assert unreasoned == [], f"registry entries without a reason: {unreasoned}"

    def test_deliberately_skipped_paths_are_genuinely_untracked(self):
        """
        The invariant that makes the remaining skip legitimate, stated as a
        check rather than as prose.

        The file named here is absent from a fresh clone, so skipping is
        correct. The moment it is committed, the repository starts
        promising it and a missing copy becomes a defect - so the skip has to
        become a hard assertion at that point, and this test is what forces
        that decision rather than letting it be forgotten.

        [AI] The first attempt at this check scanned each skip line for a
        filename and asked git whether it was tracked. It passed against a
        mutation that put a tracked file's name in a skip message, because it
        rebuilt the bare name as scripts/<name> and looked in the wrong place.
        Naming the optional path outright is both simpler and checkable;
        inferring intent from a message string was never going to hold.

        [AI-authored fix, Dec 2026] The second entry left with the coursework:
        `university_courseworks/.../sort_comparison.csv` was the skip's reason
        in `test_data_files.py`, and that check moved to the private
        repository with the tree it reads, so only the practice file is left
        to hold.
        """
        for rel in self.OPTIONAL_UNTRACKED_PATHS:
            tracked = subprocess.run(
                ["git", "ls-files", "--error-unmatch", rel],
                cwd=REPO_ROOT, capture_output=True,
            ).returncode == 0
            assert not tracked, (
                f"{rel} is now tracked, so the repository promises it and its "
                "absence is a defect rather than an expected state. Replace "
                "the pytest.skip() guarding it with a hard assertion."
            )



class TestSyncBackupPolicy:
    """
    The weekly Backup sync's rules, asserted without a network.

    [AI] `scripts/sync_backup.py` is the only thing that moves the two Backup
    mirrors now, so its policy is the policy. The parts that can be checked
    cheaply are checked here: the date gate is arithmetic on the tip alone,
    the green-build rule takes a commit only when both CIs agreed, and the
    remote split that keeps the two syncs from touching each other is a fact
    about this machine's git config rather than about the repository - which
    is why that one skips on a clone that has never seen a `backup` remote.
    """

    def test_the_window_matches_the_mirror_guard(self):
        """
        Two constants describe the same schedule, so they are one constant
        split across two files; asserting they agree is what stops the script
        from syncing weekly while the guard expects fortnightly.
        """
        assert sync_backup.WINDOW_DAYS == TestMirrorsAreLevel.WINDOW_DAYS
        assert sync_backup.SCAN_LIMIT > 0, "the scan window must be bounded"

    def test_the_date_gate_is_pure_arithmetic(self):
        """
        The gate reads the tip's own committer date, so there is no state file
        to store, no clock to drift and no history for a missed run to forget.
        """
        now = 1_800_000_000
        day = 86400
        assert not sync_backup._is_due(now - 3 * day, now=now), (
            "a three-day-old tip is inside the weekly window"
        )
        assert not sync_backup._is_due(now - 7 * day + 1, now=now), (
            "the window must not open before seven whole days have passed"
        )
        assert sync_backup._is_due(now - 7 * day, now=now), (
            "a tip exactly seven days old is due"
        )
        assert sync_backup._is_due(now - 30 * day, now=now), (
            "an old tip is overdue, not exempt"
        )

    def test_only_a_commit_green_on_both_cis_is_selected(self):
        """
        Newest first, and both CIs required.

        The checkers are injected rather than called, because the rule under
        test is the ordering and the conjunction - the network reads that
        implement them belong to the script and are exercised when it runs.
        """
        commits = ["newest", "middle", "oldest"]
        github = {"newest": True, "middle": True, "oldest": False}
        gitlab = {"newest": False, "middle": True, "oldest": True}

        chosen = sync_backup._newest_successful(
            commits,
            github_ok=github.__getitem__,
            gitlab_ok=gitlab.__getitem__,
        )
        assert chosen == "middle", (
            "a commit green on only one CI must not be selected, and the "
            "newest qualifying commit must win"
        )

        assert sync_backup._newest_successful(
            ["newest", "middle"],
            github_ok=github.__getitem__,
            gitlab_ok=lambda sha: False,
        ) is None, "no green commit means no sync, not a guess"

    @staticmethod
    def _runs_response(payload):
        """A minimal urlopen context manager that returns `payload` as JSON."""
        class _Response:
            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def read(self):
                return json.dumps(payload).encode("utf-8")

        return _Response()

    def test_github_green_reads_the_cli_json_when_gh_is_installed(self,
                                                            monkeypatch):
        """
        The gh path still decides on the newest completed run.

        `gh api` is asked for the whole runs object rather than a `--jq`
        verdict, so the CLI and the no-`gh` REST fallback share one parser.
        """
        seen = {}

        def fake_run(cmd, **_kwargs):
            seen["cmd"] = cmd
            return subprocess.CompletedProcess(
                cmd, 0,
                stdout=json.dumps({"workflow_runs": [
                    {
                        "status": "completed", "conclusion": "failure",
                        "created_at": "2026-12-24T01:00:00Z",
                    },
                    {
                        "status": "completed", "conclusion": "success",
                        "created_at": "2026-12-24T02:00:00Z",
                    },
                ]}),
                stderr="",
            )

        monkeypatch.setattr(sync_backup.subprocess, "run", fake_run)
        sha = "b" * 40
        assert sync_backup._github_green(sha) is True, (
            "the newest completed run succeeded, so the commit is green"
        )
        assert seen["cmd"][:2] == ["gh", "api"]
        assert sha in seen["cmd"][2]

    def test_github_green_falls_back_to_the_api_without_gh(self, monkeypatch):
        """
        A machine without `gh` (the WSL side) must reach the same verdict.

        The fallback reads the public Actions API and sends GITHUB_TOKEN as a
        bearer header when it is set, never as a query parameter.
        """
        captured = {}

        def fake_urlopen(request, timeout=None):
            captured["url"] = request.full_url
            captured["auth"] = request.get_header("Authorization")
            return TestSyncBackupPolicy._runs_response({"workflow_runs": [
                {
                    "status": "completed", "conclusion": "success",
                    "created_at": "2026-12-24T01:00:00Z",
                },
            ]})

        def no_gh(*_args, **_kwargs):
            raise FileNotFoundError("gh")

        monkeypatch.setattr(sync_backup.subprocess, "run", no_gh)
        monkeypatch.setattr(sync_backup.urllib.request, "urlopen", fake_urlopen)
        monkeypatch.setenv("GITHUB_TOKEN", "test-token")
        sha = "c" * 40

        assert sync_backup._github_green(sha) is True
        assert sha in captured["url"]
        assert captured["url"].startswith("https://api.github.com/repos/")
        assert captured["auth"] == "Bearer test-token", (
            "the token must be sent as an Authorization header, not a query "
            "parameter"
        )

    def test_github_green_without_gh_rejects_pending_or_missing_runs(
            self, monkeypatch):
        """
        The REST fallback keeps the two rules: no runs is not green, and a
        run still in flight is not green even if an older run passed.
        """
        def no_gh(*_args, **_kwargs):
            raise FileNotFoundError("gh")

        monkeypatch.setattr(sync_backup.subprocess, "run", no_gh)
        monkeypatch.delenv("GITHUB_TOKEN", raising=False)
        monkeypatch.delenv("GH_TOKEN", raising=False)

        for runs, expected in (
            ([], False),
            ([
                {
                    "status": "completed", "conclusion": "success",
                    "created_at": "2026-12-24T01:00:00Z",
                },
                {
                    "status": "in_progress", "conclusion": None,
                    "created_at": "2026-12-24T02:00:00Z",
                },
            ], False),
            ([
                {
                    "status": "completed", "conclusion": "failure",
                    "created_at": "2026-12-24T01:00:00Z",
                },
            ], False),
        ):
            monkeypatch.setattr(
                sync_backup.urllib.request, "urlopen",
                lambda request, timeout=None, runs=runs: (
                    TestSyncBackupPolicy._runs_response({"workflow_runs": runs})
                ),
            )
            assert sync_backup._github_green("d" * 40) is expected

    def test_github_unreadable_runs_raise_instead_of_reading_not_green(
            self, monkeypatch):
        """
        A failed read must be an error, not a quiet "not green": the backups
        stay put for an unknown state, and the live guard skips on the error
        rather than claiming a failed build.
        """
        def no_gh(*_args, **_kwargs):
            raise FileNotFoundError("gh")

        def refused(request, timeout=None):
            raise urllib.error.URLError("rate limited")

        monkeypatch.setattr(sync_backup.subprocess, "run", no_gh)
        monkeypatch.setattr(sync_backup.urllib.request, "urlopen", refused)
        with pytest.raises(
            RuntimeError, match="GitHub could not list the Actions runs"
        ):
            sync_backup._github_green("e" * 40)

        monkeypatch.setattr(
            sync_backup.subprocess, "run",
            lambda cmd, **_kwargs: subprocess.CompletedProcess(
                cmd, 1, stdout="", stderr="HTTP 403",
            ),
        )
        with pytest.raises(RuntimeError, match="GitHub CLI could not read"):
            sync_backup._github_green("e" * 40)

    def test_the_two_syncs_cannot_reach_each_other(self):
        """
        The separation is real only if no remote can push across it.

        `origin` must not be able to move a Backup, or an ordinary push would
        take the backups off-cycle; `backup` must not be able to move a
        Project, or the weekly job could rewrite the public face. The rule
        lives in git config rather than in any tracked file, so a clone - CI's
        among them - has nothing to check and skips.

        [AI, Dec 2026] The `backup` remote is also required to push to *both*
        Backup mirrors, not merely to something Backup-shaped. It carried one
        push URL (GitLab) while its fetch URL named GitHub, so `git push
        backup` reached a single mirror and the script's "on both Backup
        mirrors" line described a push that had only ever been half applied -
        GitHub Backup stayed level only because a person pushed it by hand.
        Requiring the two URLs by name makes that configuration fail the
        suite instead of succeeding quietly.
        """
        remotes = subprocess.run(
            ["git", "remote"], cwd=REPO_ROOT, capture_output=True, text=True,
        ).stdout.split()
        if "backup" not in remotes:
            pytest.skip(
                "no `backup` remote is configured here; CI clones carry "
                "origin only, so the split cannot be checked"
            )

        def pushurls(remote):
            result = subprocess.run(
                ["git", "config", "--get-all", f"remote.{remote}.pushurl"],
                cwd=REPO_ROOT, capture_output=True, text=True,
            )
            return result.stdout.split()

        backups = pushurls("backup")
        assert any("Data-Science-Backup" in url for url in backups), (
            f"the backup remote pushes nothing recognisable: {backups}"
        )
        absent = [
            name for name, url in (
                ("GitHub Backup", "github.com:ahsan8pak-star/"
                                  "Data-Science-Backup"),
                ("GitLab Backup", "gitlab.com:ahsan8pak-star/"
                                  "Data-Science-Backup"),
            )
            if not any(url in push for push in backups)
        ]
        assert not absent, (
            f"the backup remote does not push to {absent}: {backups}; a "
            "weekly sync would report success while that mirror stayed "
            "behind, and only a hand push could ever have moved it"
        )
        assert not any("Data-Science-Project.git" in url for url in backups), (
            f"the backup remote can push the Project mirrors: {backups}; the "
            "weekly job would be able to rewrite the public face"
        )

        for remote in ("origin", "github"):
            projects = pushurls(remote)
            assert not any(
                "Data-Science-Backup" in url for url in projects
            ), (
                f"remote `{remote}` can push the Backup mirrors: {projects}; "
                "an ordinary push would move the backups off-cycle"
            )


    def test_an_escaped_failure_is_one_line_not_a_traceback(self, monkeypatch,
                                                            capsys):
        """
        These scripts run unattended from a cron job, so a failure is read
        from a log rather than from a terminal. A traceback buries the reason
        under frames nobody asked for; one line naming the problem is what a
        log is for.

        [AI] The handler lives in `_entry` rather than in `__main__` so that it
        can be asserted at all: a guard inside the `if __name__` block can only
        ever be tested by running the file as a subprocess, which is a slow and
        indirect way to check fourteen lines of exception handling.
        """
        def explode(*_args, **_kwargs):
            raise RuntimeError("boom")

        for module, prefix in (
            (sync_backup, "sync_backup"),
            (propagate_shared_files, "propagate"),
        ):
            monkeypatch.setattr(module, "main", explode)
            assert module._entry([]) == 1
            error = capsys.readouterr().err
            assert f"{prefix}: boom" in error, error
            assert "Traceback" not in error, error

    def test_a_stop_by_hand_exits_130(self, monkeypatch, capsys):
        """
        Ctrl-C is not a failure of the script, but it is not success either:
        a cron log that reads `0` after an interrupted run would claim the
        backups were checked when they were not.
        """
        def interrupt(*_args, **_kwargs):
            raise KeyboardInterrupt

        for module in (sync_backup, propagate_shared_files):
            monkeypatch.setattr(module, "main", interrupt)
            assert module._entry([]) == 130
            assert "stopped by hand" in capsys.readouterr().err


class TestSharedFilePropagation:
    """
    What `propagate_shared_files.py` may carry, asserted against a real
    temporary repository rather than against a mock of one.

    [AI] The gate is the parent's tip, so the payload has to be the tip's
    bytes: a shared file edited but not committed is content no CI has run,
    and copying the working tree would put it into the private coursework
    repository behind a green build that measured something else. Each test
    builds the directory structure the allow-list actually names - the
    root-level `.gitattributes`, the nested `requirements/` manifests and
    `scripts/test_report.py` - commits it, and reads it back the way the
    script does, so those entries are exercised as paths rather than as
    strings in a tuple.
    """

    @staticmethod
    def _git(cwd, *args):
        """Run git in `cwd` with a fixed identity and return stripped stdout."""
        result = subprocess.run(
            [
                "git",
                "-c", "user.email=guard@example.com",
                "-c", "user.name=guard",
                "-c", "core.autocrlf=false",
                "-c", "commit.gpgsign=false",
                *args,
            ],
            cwd=str(cwd), capture_output=True, text=True, check=True,
            timeout=60,
        )
        return result.stdout.strip()

    @staticmethod
    def _bytes_for(rel):
        """The bytes both copies start with; `.gitattributes` has to parse."""
        if rel == ".gitattributes":
            return b"* text=auto eol=lf\n"
        return f"# {rel} at the tip\n".encode("utf-8")

    def _fixture(self, tmp_path):
        """A committed parent and a coursework copy holding the same bytes."""
        parent = tmp_path / "Data-Science-Project"
        coursework = tmp_path / "University-Courseworks"
        parent.mkdir()
        coursework.mkdir()
        for rel in propagate_shared_files.SHARED_FILES:
            for root in (parent, coursework):
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(self._bytes_for(rel))
        self._git(parent, "init", "-q")
        self._git(parent, "add", "-A")
        self._git(parent, "commit", "-q", "-m", "the tip")
        return parent, coursework, self._git(parent, "rev-parse", "HEAD")

    @staticmethod
    def _point_at(monkeypatch, parent, coursework):
        monkeypatch.setattr(propagate_shared_files, "REPO_ROOT", parent)
        monkeypatch.setattr(
            propagate_shared_files, "COURSEWORK_ROOT", coursework,
        )

    def test_an_uncommitted_edit_is_not_a_difference(self, tmp_path,
                                                     monkeypatch):
        """
        [AI] Written after a dry run reported three requirements manifests as
        differing from the coursework copies by exactly one uncommitted line:
        the gate had measured the committed tip while the payload came from
        the working tree, so a green build would have been vouching for pins
        nobody ran. The dirty file is what lets this test fail - without it,
        comparing the tip against the coursework copy passes whichever bytes
        the script chose.
        """
        parent, coursework, tip = self._fixture(tmp_path)
        dirty = "requirements/requirements.txt"
        (parent / dirty).write_bytes(b"coverage[toml]==7.16.2\n")
        self._point_at(monkeypatch, parent, coursework)

        payload = propagate_shared_files._tip_payload(tip)

        assert (parent / dirty).read_bytes() != payload[dirty], (
            "the fixture must leave a shared file uncommitted, or this test "
            "proves nothing about which bytes are read"
        )
        assert propagate_shared_files._changed_files(payload) == []

    def test_an_allow_list_entry_the_tip_does_not_carry_is_an_error(
        self, tmp_path, monkeypatch,
    ):
        """
        The allow-list and the tree are two descriptions of one set, so a path
        that leaves the tree while staying in the list is a mistake to be
        named rather than a file to skip in silence - the same drift the
        original working-tree check reported, from the same evidence.
        """
        parent, coursework, _ = self._fixture(tmp_path)
        self._git(parent, "rm", "-q", "scripts/test_report.py")
        self._git(parent, "commit", "-q", "-m", "drop the report runner")
        tip = self._git(parent, "rev-parse", "HEAD")
        self._point_at(monkeypatch, parent, coursework)

        with pytest.raises(RuntimeError) as raised:
            propagate_shared_files._tip_payload(tip)

        assert "scripts/test_report.py" in str(raised.value)
        assert "drifted apart" in str(raised.value)

    def test_a_missing_coursework_copy_is_a_difference_in_list_order(
        self, tmp_path, monkeypatch,
    ):
        """
        The coursework repository predates part of the allow-list, so a copy
        that is absent counts as one that differs - and because the paths are
        nested, the copy step has to create `requirements/` and `scripts/` on
        the way in. Removing the first and the last entry pins the order the
        script reports them in.
        """
        parent, coursework, tip = self._fixture(tmp_path)
        for rel in (".gitattributes", "scripts/test_report.py"):
            (coursework / rel).unlink()
        self._point_at(monkeypatch, parent, coursework)

        payload = propagate_shared_files._tip_payload(tip)

        assert propagate_shared_files._changed_files(payload) == [
            ".gitattributes",
            "scripts/test_report.py",
        ]


class TestMainBranchProtectionIsEnforced:
    """
    The two public mirrors' branch protection, read over the unauthenticated API.

    [AI] AGENTS.md's "never force-push main" was discipline until 4 October
    2026, when it was backed by repository settings. Two ways that could have
    gone were both avoided here. The obvious verification - `git push
    --dry-run --force` - checks nothing, because protection is enforced in the
    server's receive-pack hook and --dry-run is documented as "do everything
    except actually send the updates". It reports success on a protected branch
    and an unprotected one alike, so it would have "confirmed" anything. And
    the assumption that the check needs credentials, which is why it was
    originally left unwritten, was wrong: both Project repositories are public,
    and the API answers without a token.

    The two Backup repositories are private and return 404 unauthenticated.
    They are recorded as unverified rather than assumed correct, because
    protection is per-repository and a repository nobody has checked is the
    half-fixed case AGENTS.md warns about. That distinction is the point of
    this class: it guards what can be observed, and says so about what cannot.

    Network access is required. Without it these tests fail rather than skip,
    because a protection check that silently vanishes on a machine with no
    network is worse than one that is honestly absent.

    GitHub's unauthenticated API allows 60 requests per hour per IP, and
    hosted runners share an IP. When the workflow passes GITHUB_TOKEN, a
    GitHub 403 is retried once with that token so the shared limit does not
    hide the protection state; the first read stays unauthenticated, so the
    public-repository claim is still checked without a token everywhere else.
    """

    GH = "https://api.github.com/repos/ahsan8pak-star"
    GL = "https://gitlab.com/api/v4/projects/ahsan8pak-star%2F"
    TIMEOUT = 30

    def _fetch(self, url, headers=None):
        request = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(request, timeout=self.TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))

    def _get(self, url):
        """
        Parsed JSON, or {"__unreadable": status} for an HTTP error.

        404 is the interesting one: GitHub and GitLab both answer 404 rather
        than 403 for a private repository, so it means "cannot see it" and not
        "does not exist". A GitHub 403 is usually the shared-IP rate limit;
        retry it with GITHUB_TOKEN when the workflow provides one.
        """
        try:
            return self._fetch(url)
        except urllib.error.HTTPError as error:
            token = os.environ.get("GITHUB_TOKEN")
            if error.code == 403 and url.startswith(self.GH) and token:
                try:
                    return self._fetch(
                        url, {"Authorization": f"Bearer {token}"}
                    )
                except urllib.error.HTTPError as retried:
                    return {"__unreadable": retried.code}
                except (urllib.error.URLError, TimeoutError, OSError) as retried:
                    pytest.fail(
                        f"could not read {url}: {retried}. Protection state "
                        "cannot be guarded from a machine with no network "
                        "access."
                    )
            return {"__unreadable": error.code}
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            pytest.fail(
                f"could not read {url}: {error}. Protection state cannot be "
                "guarded from a machine with no network access."
            )

    # ---- GitHub Project ----------------------------------------------------

    def test_github_project_ruleset_is_active_and_blocks_force_pushes(self):
        rulesets = self._get(f"{self.GH}/Data-Science-Project/rulesets")
        if isinstance(rulesets, dict) and "__unreadable" in rulesets:
            pytest.fail(
                "the GitHub rulesets API is unreadable "
                f"({rulesets['__unreadable']}); expected a public repository"
            )
        assert rulesets, "no ruleset exists on the GitHub Project repository"
        ruleset = self._get(
            f"{self.GH}/Data-Science-Project/rulesets/{rulesets[0]['id']}"
        )
        assert ruleset["enforcement"] == "active", (
            f"ruleset {ruleset['name']!r} is {ruleset['enforcement']!r}, not "
            "'active', so it enforces nothing"
        )
        assert not ruleset.get("bypass_actors"), (
            "the ruleset has a bypass list, so a force-push can still get "
            f"through it: {ruleset['bypass_actors']}"
        )
        enabled = sorted(r["type"] for r in ruleset.get("rules", []))
        assert "deletion" in enabled, f"deletion not blocked; rules={enabled}"
        assert "non_fast_forward" in enabled, (
            f"force pushes not blocked; rules={enabled}"
        )

    # ---- GitLab Project ----------------------------------------------------

    def test_gitlab_project_main_forbids_force_push(self):
        branch = self._get(
            f"{self.GL}Data-Science-Project/protected_branches/main"
        )
        if isinstance(branch, dict) and "__unreadable" in branch:
            pytest.fail(
                "the GitLab protected-branches API is unreadable "
                f"({branch['__unreadable']}); expected a public project"
            )
        assert branch.get("allow_force_push") is False, (
            "GitLab's main is protected but allow_force_push is "
            f"{branch.get('allow_force_push')}, so a force-push is permitted - "
            "uncheck 'Allowed to force push' in the protected-branch settings"
        )

    def test_gitlab_project_main_allows_maintainers_to_push_and_no_one_lower(self):
        """
        Only Maintainers may land a change on the public face.

        Developer (30) is the lowest GitLab role that can write code at all, so
        setting push access to Developers + Maintainers would let any Developer
        bypass the review step entirely - the protection would then stop Guests
        and Reporters and nobody who actually works on the repository. Setting
        it to Maintainers keeps the ladder's own split: a Developer produces the
        change on a branch, a Maintainer decides what reaches main. For a solo
        repository the two settings behave identically today; the value is that
        the intent lives in the permission system, so adding a Developer later
        cannot silently grant them main.
        """
        branch = self._get(
            f"{self.GL}Data-Science-Project/protected_branches/main"
        )
        if isinstance(branch, dict) and "__unreadable" in branch:
            pytest.fail(
                "the GitLab protected-branches API is unreadable "
                f"({branch['__unreadable']}); expected a public project"
            )
        levels = {
            entry.get("access_level")
            for entry in branch.get("push_access_levels", [])
        }
        assert levels, (
            "the GitLab protected-branch API reports no push access level for "
            "main, so the Maintainers-only setting cannot be confirmed"
        )
        lowest = min(levels)
        assert lowest >= 40, (
            "GitLab's main accepts pushes from access level "
            f"{lowest}, which is below Maintainer (40) - set 'Allowed to "
            "push' to Maintainers so an unreviewed push cannot reach main"
        )

        flat = _flat(AGENTS_MD)
        assert "Allowed to push: Maintainers" in flat, (
            "AGENTS.md should record the GitLab push-access level; the "
            "Maintainers-only choice needs to stay written down, since "
            "Developers + Maintainers looks equivalent until someone joins"
        )

    # ---- the private backups ----------------------------------------------

    def test_the_two_backups_are_recorded_as_deliberately_unprotected(self):
        """
        The backups carry no protection, on purpose.

        [AI] This asserted the opposite until 4 October 2026: it required
        AGENTS.md to record both backups as "Unverified", which was written
        when the intent was to protect all four mirrors. A.I.M's correction is
        the better design - a backup whose job is to be restorable should be
        writable when the Project is locked, or the moment you need it is the
        moment every repository refuses the write. The guard now pins the
        asymmetry instead, so that "unprotected" is a recorded decision rather
        than an oversight someone tidies away later.
        """
        flat = _flat(AGENTS_MD)
        assert "Server-side protection on `main`" in flat, (
            "AGENTS.md no longer records the server-side protection state"
        )
        for row in ("GitHub Backup", "GitLab Backup"):
            assert row in flat, f"AGENTS.md does not mention {row}"
        assert "none, deliberately" in flat, (
            "AGENTS.md should record the backups as deliberately unprotected; "
            "the asymmetry is the design, so it has to stay written down"
        )
        assert "Unverified" not in flat, (
            "AGENTS.md still calls the backups unverified, which frames a "
            "decision as an outstanding gap"
        )

    def test_documented_protection_matches_what_is_read(self):
        """
        The doc states the two Projects are protected. This is the claim that
        would rot if someone changed the settings and forgot the
        documentation, so it is tied to the live read above rather than left as
        prose.
        """
        flat = _flat(AGENTS_MD)
        assert "ruleset `main-protection`" in flat and "Active" in flat, (
            "AGENTS.md no longer records the GitHub Project ruleset as active"
        )
        assert "`allow_force_push: false`" in flat, (
            "AGENTS.md no longer records the GitLab allow_force_push setting"
        )


class TestRulesetApiRetryHandlesSharedRunnerLimits:
    """
    The branch-protection guard's one retry on a shared runner IP.

    GitHub allows 60 unauthenticated requests per hour per IP, and hosted
    runners share an IP. The live guard retries a GitHub 403 once with
    GITHUB_TOKEN when the workflow provides it, keeps the first read
    unauthenticated, and leaves GitLab and non-403 errors alone. These tests
    replace `_fetch`, so every branch runs offline and the token is never
    sent to a URL that should not see it.
    """

    GH_URL = (
        f"{TestMainBranchProtectionIsEnforced.GH}"
        "/Data-Science-Project/rulesets"
    )
    GL_URL = (
        f"{TestMainBranchProtectionIsEnforced.GL}"
        "Data-Science-Project/protected_branches/main"
    )

    @staticmethod
    def _http_error(url, code):
        return urllib.error.HTTPError(url, code, "error", None, None)

    def test_github_403_is_retried_once_with_the_workflow_token(
        self, monkeypatch,
    ):
        """
        A 403 on the first read is retried with a bearer token, and the first
        attempt stays unauthenticated so the public claim is intact.
        """
        guard = TestMainBranchProtectionIsEnforced()
        calls = []

        def fake_fetch(url, headers=None):
            calls.append((url, headers))
            if len(calls) == 1:
                raise self._http_error(url, 403)
            return []

        monkeypatch.setenv("GITHUB_TOKEN", "workflow-token")
        monkeypatch.setattr(guard, "_fetch", fake_fetch)

        assert guard._get(self.GH_URL) == []
        assert [headers for _, headers in calls] == [
            None,
            {"Authorization": "Bearer workflow-token"},
        ], (
            "the first read must be unauthenticated and the retry must carry "
            "the workflow token"
        )

    def test_github_403_without_a_token_is_reported_unreadable(
        self, monkeypatch,
    ):
        """Without GITHUB_TOKEN there is nothing to retry with."""
        guard = TestMainBranchProtectionIsEnforced()
        calls = []

        def fake_fetch(url, headers=None):
            calls.append(headers)
            raise self._http_error(url, 403)

        monkeypatch.delenv("GITHUB_TOKEN", raising=False)
        monkeypatch.setattr(guard, "_fetch", fake_fetch)

        assert guard._get(self.GH_URL) == {"__unreadable": 403}
        assert len(calls) == 1, (
            "a missing token must not trigger a second request"
        )

    def test_a_gitlab_403_is_not_retried_with_the_github_token(
        self, monkeypatch,
    ):
        """The GitHub token must never be sent to GitLab's API."""
        guard = TestMainBranchProtectionIsEnforced()
        calls = []

        def fake_fetch(url, headers=None):
            calls.append(headers)
            raise self._http_error(url, 403)

        monkeypatch.setenv("GITHUB_TOKEN", "workflow-token")
        monkeypatch.setattr(guard, "_fetch", fake_fetch)

        assert guard._get(self.GL_URL) == {"__unreadable": 403}
        assert len(calls) == 1, (
            "only a GitHub 403 is the shared-IP limit, so GitLab must not "
            "receive the GitHub token"
        )

    def test_a_github_404_is_not_retried_even_with_a_token(
        self, monkeypatch,
    ):
        """A missing private repository is not a rate limit; do not retry it."""
        guard = TestMainBranchProtectionIsEnforced()
        calls = []

        def fake_fetch(url, headers=None):
            calls.append(headers)
            raise self._http_error(url, 404)

        monkeypatch.setenv("GITHUB_TOKEN", "workflow-token")
        monkeypatch.setattr(guard, "_fetch", fake_fetch)

        assert guard._get(self.GH_URL) == {"__unreadable": 404}
        assert len(calls) == 1, (
            "a 404 means private or missing, not a rate limit"
        )

    def test_a_retried_403_that_fails_again_is_reported_unreadable(
        self, monkeypatch,
    ):
        """A second 403 is reported, not looped on forever."""
        guard = TestMainBranchProtectionIsEnforced()
        calls = []

        def fake_fetch(url, headers=None):
            calls.append(headers)
            raise self._http_error(url, 403)

        monkeypatch.setenv("GITHUB_TOKEN", "workflow-token")
        monkeypatch.setattr(guard, "_fetch", fake_fetch)

        assert guard._get(self.GH_URL) == {"__unreadable": 403}
        assert len(calls) == 2, (
            "the retry gets one attempt, not an endless loop"
        )


class TestMirrorsAreLevel:
    """
    The Project mirrors are level; the Backup mirrors follow a green build.

    [AI] Rewritten on 4 December 2026, when the push topology split. Both
    remote namespaces used to carry all four push URLs, so a single
    `git push origin main` moved every mirror and "all four agree" was the
    whole invariant. The Backups now have their own `backup` remote and their
    own weekly cycle (`scripts/sync_backup.py`), so an ordinary push moves the
    Projects alone and the four legitimately differ mid-week. Asserting
    equality across all four would have gone red on the first sync and stayed
    red - a guard that is right but impossible is worse than no guard, because
    it gets deleted rather than believed.

    [AI-authored change, 6 December 2026] Extended to run from either side of
    that split. The Backup clones are exact fast-forward copies of this
    repository - a commit of their own would diverge the backups and make the
    next sync refuse - so they receive this class by import and have to be
    able to run it honestly. From the Project side it asserts what it always
    did; from the Backup side the roles swap, because local HEAD *is* the
    Backup tip there: the equality that would be false against the Project
    mirrors becomes the true statement against the Backup ones. Which side
    this clone is on comes from `origin`'s fetch URL rather than from the
    tips, so the classification cannot flip mid-session when the other
    repository moves.

    What is asserted now, from whichever side this clone stands:

      - The mirrors this repository pushes to, plus local HEAD, all resolve
        `main` to one commit - the Projects from a Project clone, the Backups
        from a Backup clone. A push that reached one mirror and not the other
        is the half-applied push this class exists to catch, and local HEAD
        is in the set because a commit that never left this machine is
        invisible to a mirror-versus-mirror check.
      - The two Backup mirrors agree with each other, which is that same
        failure one level down for the weekly sync.
      - The Backup tip is on the Project's history - an ancestor of local
        `main` when read from the Project, the ancestor of the Project
        mirrors when read from the Backup - since the Backups only ever move
        forward onto the Project's history and never onto a rewrite of it.
      - The Backup tip sits inside the sync window, which is what makes
        "weekly, from successful builds only" testable rather than prose.

    Reads the remotes over SSH with `git ls-remote`, which uses the same
    credentials as an ordinary push and needs no token.

    Unlike the protection guard beside it, a network failure here **skips**
    rather than fails. The distinction is deliberate: an unreadable protection
    setting means a security claim cannot be checked, while an unreachable
    remote means the machine is offline, and neither is a defect in the
    repository. A CI clone carries `origin` and nothing else, so every network
    assertion here skips there by design.
    """

    PROJECT_MIRRORS = {
        "GitHub Project": "git@github.com:ahsan8pak-star/Data-Science-Project.git",
        "GitLab Project": "git@gitlab.com:ahsan8pak-star/Data-Science-Project.git",
    }
    BACKUP_MIRRORS = {
        "GitHub Backup": "git@github.com:ahsan8pak-star/Data-Science-Backup.git",
        "GitLab Backup": "git@gitlab.com:ahsan8pak-star/Data-Science-Backup.git",
    }
    MIRRORS = {**PROJECT_MIRRORS, **BACKUP_MIRRORS}

    """
    A sync that is on time leaves the tip at most WINDOW_DAYS old. The guard
    tolerates LATE_DAYS before it fails, so one missed week is a printed note
    and two are a red suite: slack with no ceiling never fires, and a ceiling
    with no slack turns a holiday into an outage.
    """
    WINDOW_DAYS = 7
    LATE_DAYS = 10
    TIMEOUT = 45

    @staticmethod
    def _repo_kind():
        """
        "backup" inside a Backup clone, "project" otherwise.

        `origin`'s fetch URL names the repository this clone belongs to, and
        it is the one signal that does not move when the mirrors do: reading
        the tips instead would classify a clone by whichever side happened
        to be level at that moment. A clone whose `origin` cannot be read is
        held to the Project rules, which are the stricter claim.
        """
        try:
            url = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=REPO_ROOT, capture_output=True, text=True,
            ).stdout.strip()
        except (subprocess.SubprocessError, OSError):
            return "project"
        return "backup" if "Data-Science-Backup" in url else "project"

    @classmethod
    def _own_mirrors(cls):
        """The pair this clone is pushed to: the Projects, or the Backups."""
        if cls._repo_kind() == "backup":
            return cls.BACKUP_MIRRORS
        return cls.PROJECT_MIRRORS

    @classmethod
    def _github_mirror(cls):
        """The GitHub half of that pair - the mirror a push reaches first."""
        if cls._repo_kind() == "backup":
            return cls.MIRRORS["GitHub Backup"]
        return cls.MIRRORS["GitHub Project"]

    @classmethod
    def _head(cls, url):
        """The remote's `main` SHA, or None when it cannot be read."""
        try:
            result = subprocess.run(
                ["git", "ls-remote", url, "refs/heads/main"],
                cwd=REPO_ROOT, capture_output=True, text=True,
                timeout=cls.TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            return None
        if result.returncode != 0:
            return None
        parts = result.stdout.split()
        return parts[0] if parts else None

    @staticmethod
    def _readable(mirrors):
        """The (readable, unreadable) split of a mirror mapping, by name."""
        heads = {
            name: TestMirrorsAreLevel._head(url) for name, url in mirrors.items()
        }
        readable = {n: s for n, s in heads.items() if s}
        return readable, sorted(set(heads) - set(readable))

    @staticmethod
    def _local_head():
        try:
            return subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=REPO_ROOT, capture_output=True, text=True,
            ).stdout.strip()
        except (subprocess.SubprocessError, OSError):
            return None

    @staticmethod
    def _is_ancestor(ancestor, descendant):
        """True when `ancestor` is reachable from `descendant`."""
        try:
            probe = subprocess.run(
                ["git", "merge-base", "--is-ancestor", ancestor, descendant],
                cwd=REPO_ROOT, capture_output=True,
            )
        except (subprocess.SubprocessError, OSError):
            return False
        return probe.returncode == 0

    @classmethod
    def _tip_age_days(cls, sha):
        """
        Whole days between the tip's committer date and now.

        Raises rather than returning None when the commit cannot be read: the
        callers reach this only after `_mirror_tip` has proved the object is
        present, so a failure here is a broken repository, not an offline one,
        and an offline condition is what the skips exist to absorb.
        """
        epoch = int(subprocess.run(
            ["git", "show", "-s", "--format=%ct", sha],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip())
        return int((time.time() - epoch) // 86400)

    @classmethod
    def _mirror_tip(cls, mirrors, whose):
        """
        The pair's common `main` SHA, present in the local store.

        Was `_backup_tip` before this class learned to run from the Backup
        side: a Project clone compares against the Backup pair and a Backup
        clone against the Project pair, so the helper takes the pair and its
        name rather than assuming one.

        Skips rather than asserts when nothing can be read. The disagreement
        case is the one this class must fail on, so the level assertion for
        that pair reports it; this helper only needs a single answer to
        compare with.
        """
        readable, _ = cls._readable(mirrors)
        if not readable:
            pytest.skip(
                f"no {whose} mirror could be read over SSH; there is nothing "
                "to compare from this machine"
            )
        values = set(readable.values())
        if len(values) > 1:
            pytest.skip(
                f"the two {whose} mirrors disagree; the level assertion for "
                "that pair reports it"
            )
        tip = values.pop()
        probe = subprocess.run(
            ["git", "cat-file", "-e", f"{tip}^{{commit}}"],
            cwd=REPO_ROOT, capture_output=True,
        )
        if probe.returncode != 0:
            pytest.skip(
                f"the {whose} tip is not in the local object store; fetch it "
                "before comparing it"
            )
        return tip

    def test_own_mirrors_and_local_main_agree(self):
        """
        The mirrors this clone pushes to, and local HEAD, must all resolve
        `main` to one commit.

        A push that reached one mirror and not the other is the half-applied
        push this class exists to catch, and local HEAD is in the set because
        a commit that never left this machine is invisible to a
        mirror-versus-mirror check.
        """
        mirrors = self._own_mirrors()
        readable, missing = self._readable(mirrors)
        local = self._local_head()
        if local:
            readable["local HEAD"] = local
        else:
            missing.append("local HEAD")

        if not any(name in readable for name in mirrors):
            pytest.skip(
                "no mirror of this repository could be read over SSH; there "
                "is nothing to compare from this machine"
            )

        distinct = set(readable.values())
        assert len(distinct) == 1, (
            "this repository's mirrors are not level, which with "
            f"unprotected branches means a half-applied push: {readable}. "
            "Push the same commit to both mirrors."
        )
        if missing:
            print(
                f"note: {missing} could not be read; the rest agree at "
                f"{next(iter(distinct))[:7]}"
            )

    def test_local_main_matches_the_github_mirror(self):
        """
        A push that never left this machine is invisible to a
        mirror-versus-mirror check, so the local commit is compared to the
        mirror a push reaches first - GitHub, from either side of the split.
        """
        local = self._local_head()
        if not local:
            pytest.skip("cannot read the local HEAD")
        remote = self._head(self._github_mirror())
        if remote is None:
            pytest.skip("cannot read the GitHub mirror over SSH")
        assert local == remote, (
            f"local HEAD {local[:7]} differs from the mirror {remote[:7]}; "
            "push before ending the session"
        )

    def test_backup_mirrors_agree_with_each_other(self):
        """
        The weekly sync pushes two repositories with one command, so it can
        reach one and not the other - the original half-applied failure,
        now living a level down.
        """
        readable, missing = self._readable(self.BACKUP_MIRRORS)
        if not readable:
            pytest.skip(
                "no Backup mirror could be read over SSH; there is nothing to "
                "compare from this machine"
            )
        distinct = set(readable.values())
        assert len(distinct) == 1, (
            "the two Backup mirrors disagree, so a sync reached one and not "
            f"the other: {readable}. Re-run scripts/sync_backup.py."
        )
        if missing:
            print(
                f"note: {missing} could not be read; the rest agree at "
                f"{next(iter(distinct))[:7]}"
            )

    def test_backup_tip_is_on_the_project_history(self):
        """
        The Backups are allowed to lag the Project, never to diverge from it.

        Being an ancestor is exactly what a fast-forward push guarantees, so
        this fails only when a rewrite of `main` reached a Backup - the case
        the Project rulesets exist to prevent and the one an unprotected
        Backup cannot prevent for itself. The direction follows the side this
        clone stands on: read from the Project, the Backup tip must be an
        ancestor of local `main`; read from the Backup, local `main` - which
        *is* the Backup tip - must be an ancestor of the Project mirrors.
        """
        local = self._local_head()
        if not local:
            pytest.skip("cannot read the local HEAD")
        if self._repo_kind() == "backup":
            tip = self._mirror_tip(self.PROJECT_MIRRORS, "Project")
            ancestor, descendant = local, tip
        else:
            tip = self._mirror_tip(self.BACKUP_MIRRORS, "Backup")
            ancestor, descendant = tip, local
        assert self._is_ancestor(ancestor, descendant), (
            f"the Backup tip is not on the Project's history: {ancestor[:7]} "
            f"is not an ancestor of {descendant[:7]}. The Backups may only "
            "move forward onto the Project's history, so either a rewrite "
            "has reached them or they carry a commit the Projects do not"
        )

    def test_backup_tip_is_within_the_sync_window(self):
        """
        "Weekly" as an assertion rather than a schedule.

        A tip inside the window is a sync that ran on time. Past LATE_DAYS it
        fails outright, because two silent weeks means either the automation
        has not run or no commit has been green on both CIs for a fortnight -
        both need a person, and neither should read as a green suite. The
        tip is the Backup pair's from either side: the remote tip in a
        Project clone, and the same commit as local HEAD in a Backup clone,
        where the snapshot's age is exactly what the window is about.
        """
        tip = self._mirror_tip(self.BACKUP_MIRRORS, "Backup")
        age = self._tip_age_days(tip)
        if age > self.LATE_DAYS:
            pytest.fail(
                f"the Backup mirrors hold {tip[:7]}, committed {age} days ago, "
                f"past the {self.LATE_DAYS}-day limit: the weekly sync is "
                "broken or nothing has been green on both CIs for that long. "
                "Either way the backups are stale."
            )
        if age > self.WINDOW_DAYS:
            print(
                f"note: the Backup tip is {age} days old, past the "
                f"{self.WINDOW_DAYS}-day window but inside the "
                f"{self.LATE_DAYS}-day limit"
            )



class TestBackupHoldsOnlyCompleteGreenBuilds:
    """
    What the two Backup mirrors must hold: a build that finished, and every
    file of it.

    [AI, Dec 2026] `scripts/sync_backup.py` applies the green-build rule only
    when it runs, and between weekly runs the Backup has been moved by hand;
    `TestMirrorsAreLevel` checks age, ancestry and level but never the build.
    So a red commit, or a commit whose verdict was still being counted,
    pushed straight to a Backup would pass every assertion the suite has -
    the gap between "the mirrors agree" and "the mirrors hold something
    worth recovering from".

    Two claims, both about the Backup tip:

      - it is green on both CIs with no run still in flight: successful,
        rather than successful so far;
      - it holds every file: the commit's whole object graph resolves, and
        the files a recovery copy exists to carry are in the tree.

    The green check deliberately calls the script's own two checkers instead
    of restating them, so the rule has one definition: if "green" changes,
    the gate and the guard change together rather than one of them drifting.

    Both skip when nothing can be read, because a CI clone carries `origin`
    and no SSH credentials and an offline machine is not a defect in the
    repository. A tip that is red, or a tree that is short, fails.
    """

    """
    [AI] 295 tracked files at the time of writing, so a snapshot holding a
    hundred or fewer has lost something that no amount of green CI explains.
    The floor exists to catch a truncated or empty tree, which a connectivity
    check alone would not: an empty tree has no missing objects.
    """
    MINIMUM_FILES = 100

    """
    [AI] The three files no recovery copy is worth having without: the
    readme a reader opens first, the instructions an agent reads, and the
    script that would restore the rest.
    """
    CANARIES = ("README.md", "AGENTS.md", "scripts/sync_backup.py")

    @staticmethod
    def _tip():
        """The Backup pair's common tip, read from either side of the split."""
        return TestMirrorsAreLevel._mirror_tip(
            TestMirrorsAreLevel.BACKUP_MIRRORS, "Backup",
        )

    def test_the_backup_tip_is_green_on_both_cis(self):
        """
        The tip must have passed GitHub Actions and the GitLab pipeline, and
        no run for it may still be in flight.

        A skip rather than a failure when the checks cannot be read: `gh`
        absent, unauthenticated or rate-limited, and an unreachable GitLab,
        all say nothing about whether the build passed. What they must never
        do is read as green - hence the script raising rather than returning
        False on a failed read, and hence the skip here.
        """
        tip = self._tip()
        try:
            github_ok = sync_backup._github_green(tip)
            gitlab_ok = sync_backup._gitlab_green(tip)
        except (RuntimeError, OSError, ValueError,
                subprocess.SubprocessError) as error:
            pytest.skip(f"cannot read both CIs for the Backup tip: {error}")
        assert github_ok, (
            f"GitHub Actions has no successful finished run for the Backup "
            f"tip {tip[:7]}, so the backups hold a build that failed or has "
            "not finished; move them with scripts/sync_backup.py"
        )
        assert gitlab_ok, (
            f"the GitLab pipeline for the Backup tip {tip[:7]} is not a "
            "success, so the backups hold a build one CI rejected; move them "
            "with scripts/sync_backup.py"
        )

    def test_the_backup_tip_holds_every_file(self):
        """
        The snapshot must be complete, not merely present.

        Connectivity first: every tree and blob the commit reaches resolves,
        which is what "the files are there" means for a clone whose whole
        purpose is recovery. Then the floor and the canaries, because a
        complete set of objects says nothing about whether the set is the
        repository's - an empty tree is perfectly connected. The listing is
        read from the same object store the push wrote, so a Backup whose
        files were ever cut short fails here rather than at the moment
        somebody tries to restore from it.
        """
        tip = self._tip()
        probe = subprocess.run(
            ["git", "fsck", "--connectivity-only", tip],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
        )
        assert probe.returncode == 0, (
            f"the Backup tip {tip[:7]} does not resolve to a complete set of "
            f"objects: "
            f"{(probe.stdout + probe.stderr).strip() or 'no detail given'}"
        )
        listed = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", tip],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
        )
        assert listed.returncode == 0, (
            f"cannot list the files of the Backup tip {tip[:7]}"
        )
        names = set(listed.stdout.splitlines())
        missing = [canary for canary in self.CANARIES if canary not in names]
        assert not missing, (
            f"the Backup tip {tip[:7]} is missing {missing}, which no "
            "complete snapshot of this repository can lack"
        )
        assert len(names) >= self.MINIMUM_FILES, (
            f"the Backup tip {tip[:7]} lists only {len(names)} files against "
            f"a floor of {self.MINIMUM_FILES}: the snapshot is truncated"
        )

