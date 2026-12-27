# AGENTS.md — root entrypoint

Markdown reference: [Markdown Cheat Sheet](https://www.markdownguide.org/cheat-sheet/)

---

The full instruction set lives in `agentic_models/AGENTS.md` (read it before
acting). This file is the compact version: only what an agent is likely to
miss. Rule 14 (context-first) applies in both Plan and Build mode.

## Commands

- `.venv-win` access: `(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& c:\Users\A.I.M\C.S\Data-Science-Project\.venv-win\Scripts\Activate.ps1)`
- `.venv-wsl` access: `source .venv-wsl/bin/activate`
- Windows interpreter: `.venv-win/Scripts/python.exe` (3.14.5).
- WSL/Linux interpreter: `.venv-wsl/bin/python` (3.12.3).
- Full suite: `.venv-win/Scripts/python.exe -m pytest` (1634 passed).
- WSL suite: `.venv-wsl/bin/python -m pytest` (1634 passed).
- One test file: `.venv-win/Scripts/python.exe -m pytest tests/test_scripts/test_repo_doc_numbers.py`
- Never use bare `python`/`python3` — it resolves to the system interpreter.
- Bare `pytest` works after activation; still prefer `python -m pytest` for reproducibility.
- `-ra` is in addopts, so skipped tests print their reason in the summary alongside other non-passing outcomes. Use `-W error` to turn warnings into failures when triaging.

## Architecture

- Python is primary. Java/Python parity checking moved with the assessed coursework to the private coursework repository on 2 December 2026.
- `agentic_models/AGENTS.md` holds the rules, rotation tables and model ceilings. `agentic_models/TASK_MODEL_GUIDE.md` maps tasks to models and effort levels.
- `git_repo_progress/PROGRESSION.md` — narrative record; session log now lives in `git_repo_progress/YYYY/YYYY-MM_SESSIONS.md` (rule 13, append-only).
- `git_repo_progress/HISTORY_REVIEW.md` — WWW/EBI retrospective.
- Two venvs, named per platform: `.venv-win/` and `.venv-wsl/`. Both are ignored by git.

## Key rules

- **Rule 12** — conventional `type(scope):` commit subjects (every commit carries a scope naming the file or folder touched).
- **Rule 13** — a session-log row per session, appended to the current month's file under `git_repo_progress/YYYY/YYYY-MM_SESSIONS.md`; historical rows append-only. `PROGRESSION.md` keeps sections 1-6 (narrative) plus an index to the monthly files.
- **Rule 14** — read relevant context before acting (Plan and Build). Ask when the fit is suboptimal.
- Coverage: `branch = true`, `source = python`, 99% lines / 95% branch.
- Docs and guards must agree: test counts, coverage figures, README tree, file scores. A stale number must fail the suite.

## Model discipline — does the model interrupt to offer a better alternative?

**No.** An agent cannot switch models mid-session — model selection happens in the OpenCode console (`/models`), not from inside a conversation. What the agent *does* do:

- Before a long run, or when a model feels wrong, pause and **ask the user** whether to switch to a better free model. Do not silently continue on a suboptimal model.
- If the task is wrong for the current model (wrong window, wrong variant/effort level, logged route), **decline and recommend three ranked models, best first**, with a one-line reason each. Name what has *not* been done yet. Nothing is edited until A.I.M picks a model.
- Variants/effort levels (where a model offers them) run `low` → `medium` → `high` → `xhigh` → `max`. Pick the lowest level that solves the task; `max` on a trivial task is waste, not quality. Space Bunny offers the full range; most models in the rotation run at a fixed effort.
- For simple mechanical repo operations — `git status`, `git add`, `git commit`, `git push`, `git pull`, branch syncs, simple PR text, and sync scripts — prefer the smallest model that can do the job. The default is `Ling 3.1 Flash Free` or `Ling 3.0 Flash Fin Free`; use `MiMo-V2.6-Flash Free` for short commit-message drafting, and keep `Space Bunny`, `LongCat`, and the large reasoning models for the long-context or debugging tasks.

Check the model is correct, reasonable and efficient for the task: token cost, time, and variant/effort level. A larger window is not always better — a 256K model is the right tool for a single-file edit.

Verify route ceilings from the `models.dev` registry, not a model card: MiMo-V2.6-Flash is 200,000 on this route and 1,048,576 elsewhere.

Privacy: Space Bunny Free and LongCat 2.5 Preview Free are zero-retention. Everything else may train on data. Do not send personal data to a non-zero-retention route.

If a model is missing from the Zen `/models` list, treat it as a reason to pick the next-best row, not to force a removed route.

## Freebuff fallback — models and thinking levels

When OpenCode's free usage times out, work runs here. Full detail sits in
`agentic_models/AGENTS.md` §"Buffy (Freebuff) fallback". Model choice is in the
picker under the composer (**Auto** by default; **Advanced Mode** shows every
row).

- **Levels, low to high:** `minimal` (Instant) → `low` → `medium` (Balanced) →
  `high` → `xhigh` (Extra high) → `max` (Max) → `ultra` (local harnesses only).
  Each model offers its own ladder; a higher request clamps down to the nearest
  lower rung. Default is `high` unless the model states otherwise.
- **Instant** — light reasoning, quickest: syntax sorting, typos, renames,
  one-line fixes and simple questions. **Balanced / Default** — thinks the task
  through: best for most work. **Max** — most reasoning, slowest: hard bugs,
  large changes, architecture and comprehensive prompts. Never spend Max on
  syntax work.
- **Models:** DeepSeek V4.1 Flash (text + image, 1,048,576, Instant / Balanced /
  High / Max, free) is the default all-rounder. MiMo v2.6 Flash Fast (text +
  image, fixed effort, free) suits boilerplate, docs and commit text only.
  Muse Spark 1.3 is a free 1M reasoning row (no images). GLM 5.3 Flash (1M,
  images) is retired from the catalogue since 6 November 2026 and is kept only
  for saved picks, so a new chat may not see it. Gemini 4 Argon takes text,
  image, file, audio and video but is premium. Solar Pro 4 / Mini 4.5 are
  text-only short promotions.
- **Privacy:** DeepSeek V4.1 Flash, both Solars and Muse Spark 1.3 may train on
  data; MiMo v2.6 Flash Fast, GLM 5.3 Flash and the premium rows are marked
  service. Never put `.env` values, keys or personal data in a prompt.
- **Presets (27 December 2026 source):** full access — Instant and Balanced
  are DeepSeek V4.1 Flash at `low` (Balanced changed from `high` on
  17 December 2026); Powerful is at `max`. Limited access — Instant and
  Balanced are DeepSeek V4.1 Flash Slow or a zero-priced free row; Powerful is
  DeepSeek V4.1 Flash at `high`, or Muse Spark 1.3 for a subscriber or a
  balance of 100 freebucks or more. Chat-mode Balanced is DeepSeek V4.1 Flash
  Slow at every tier. New free accounts may start at Powerful behind one
  switch and step to Balanced, then Free, as hours are spent. Detail:
  §"Presets, access tiers and daily hours" in `agentic_models/AGENTS.md`.
- **Daily hours:** one pool per account, refilled at midnight local time, no
  carry-over. Free plan: US 30; UK, Canada and Australia 21; France, Spain and
  Italy 12; other regions 5; VPN or proxy 4. Paid plans (full / limited):
  Starter 50/21, Plus 80/40, Pro 130/70. A session is one hour on one model;
  ×1/×2/×3 costs 1/2/3 hours per session-hour; unused time returns. Zero-hour
  rows: Beam 1.0, Glyph Cluster and Nemotron 3.5 Lightning.

## Ollama local fallback — models, settings and prompt discipline

When a task should not leave the machine, it runs on the local Ollama tier
(configured in `~/.config/opencode/opencode.json`, server on
`localhost:11434`). Full detail — verified against the machine on 25
December 2026 — sits in `agentic_models/OLLAMA.md`. Read that before
routing; the summary is below.

- **Nine models, four roles:** qwen2.5-coder 3b/7b/14b (code, up to 32,768
  context — *below* OpenCode's 64k floor, scratch work only), qwen3.5:9b
  (agentic, 262,144, vision + thinking), deepseek-r1:8b (maths, thinking),
  phi4-mini (fast logic, no thinking), gemma4 e4b/12b (vision, audio,
  thinking), nomic-embed-text (embeddings only, never `/api/chat`).
- **Context:** Ollama defaults to 4k under 24 GiB VRAM; OpenCode needs
  64k+. Raise it with the app slider or
  `OLLAMA_CONTEXT_LENGTH=64000 ollama serve` (not yet set on this machine
  as of 25 December 2026).
- **Thinking:** send `"think": true` / `false` / `null` only on the four
  thinking rows — deepseek-r1:8b, qwen3.5:9b, gemma4:e4b, gemma4:12b.
- **Routing discipline (binding):** before a task runs on any model — local,
  OpenCode or Freebuff — state the **exact model** (full tag), the **exact
  setting** (`think` value and context, or effort level) and a **refined
  prompt** in Goal / Files / Constraints / Verify shape. If a more
  appropriate model exists, either switch to it automatically or state it
  with its setting and refined prompt instead; never let a task go through
  on the default row silently.

## Project rules (load-bearing, not optional)

- **The OOP lane is frozen.** `python/object_oriented_programming/` — specifically `decorator.py`, `generator.py`, `multitasking.py`, `dice.py` — must not be moved, renamed, or have imports rewritten.
- **Never commit `.env`** — it holds local credentials and is gitignored.
- **`transactions.py` saves `transactionv1.xlsx` to the current working directory** via a relative path. Do not "fix" it — tests encode this CWD-relative behaviour with `monkeypatch.chdir(tmp_path)`.
- **`qrcode_generator.py` saves PNGs relative to the CWD** — do not hardcode the script's own directory. Tests point it at `tmp_path`.
- **Entry points are content-named, not `def main()`.** Only `imperative_programming/fundamental_topics/main.py` keeps `def main()` by design.
- **Text files are LF**, enforced by `.gitattributes` (`* text=auto eol=lf`, with `.joblib` / `.xlsx` / `.pdf` marked binary).
- **Rule 15** — a `.gitignore` entry only protects an untracked file, so ignored files must also be untracked. The seven tracked exceptions are named in `tests/test_scripts/test_repo_hygiene.py` (five `syntax_exercises/*.txt` fixtures and two `roadmap/*.pdf` guides).


## GitHub repository URL convention

- Every Git action update must explicitly include the canonical repository URL: `https://github.com/ahsan8pak-star/Data-Science-Project`.
- Every commit message body must include a line: Repository: https://github.com/ahsan8pak-star/Data-Science-Project.
- Preserve the existing Conventional Commit subject and co-author trailer conventions.
## Commit conventions

Full reference (with task-to-keyword table and footer phrases): `agentic_models/COMMIT_KEYWORDS.md`.

| Prefix | Task it covers | Example |
| --- | --- | --- |
| `feat` | New feature / source file / script | `feat(generator.py): add QR-code entry point` |
| `fix` | Bug fix / runtime error | `fix(clock.py): resolve timing drift` |
| `docs` | Documentation only | `docs(README.md): update setup commands` |
| `style` | Formatting only, no logic | `style(imports): sort imports` |
| `refactor` | Restructure / move, no behaviour change | `refactor(alarm_clock.py): move to syntax_exercises` |
| `perf` | Performance improvement | `perf(search.py): cache lookups` |
| `test` | Add / modify tests | `test(test_ranking_docs.py): guard heading drift` |
| `build` | Build system / dependencies | `build(requirements.txt): pin coverage` |
| `ci` | CI / pipeline workflow | `ci(workflow): add pytest run` |
| `chore` | Maintenance / housekeeping | `chore(.gitignore): ignore .env` |
| `revert` | Undo a previous commit | `revert(clock.py): undo the timing-drift fix` |

- Every commit carries a scope naming the file or folder touched: `fix(generator.py): resolve import error`, not `fix: resolve import error`.
- Breaking changes: append `!` (`feat(api)!: ...`) and/or a `BREAKING CHANGE:` footer.
- Footer phrases: `Closes #N`/`Fixes #N`/`Resolves #N` (close issue), `Refs #N` (reference), `Co-authored-by:` (attribution).
- Non-standard prefixes like `file(...)` break commitlint, changelogs and Semantic Release.

## WWW / EBI (What Went Well / Evidence-Based Improvements)

The retrospective in `git_repo_progress/HISTORY_REVIEW.md` (554 lines) applies this framework to the whole 22-week record. Preserve its lessons:

- **What worked:** context-first rule 14, conventional commits (rule 12), pinned interpreters, guards that make stale numbers fail, branch coverage, two-tier weighting in `FILE_RANKING_GUIDE.md`.
- **What went wrong:** 123 scope-less commits in June against 2 in October; mass mechanical commits of 82–261 files; the `Python/` → `python/` case rename done as a two-hop; an 886-line README diff inside one path commit.
- **Evidence-based improvements:** `.mailmap` for identity, a guard that fails on being correct (fixed by checking internal consistency instead), the 14.7% test-asserting-the-repo tripwire, and a ratchet rather than a tripwire on coverage figures.
- A suite that only ever ran on one operating system was not cross-platform; platform limitations must be named in `skipif` reasons, not hidden.

## When updating docs

- Bump the suite count everywhere it is quoted (AGENTS.md, PROGRESSION.md, FILE_RANKING_GUIDE.md).
- Refresh coverage figures and their retrieval date together.
- Record whether a model was removed because it was discontinued or because it was unwanted — the distinction matters later.
