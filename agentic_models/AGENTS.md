# AGENTS.md — Project Instructions for AI Agents and Collaborators

Markdown reference: [Markdown Cheat Sheet](https://www.markdownguide.org/cheat-sheet/)

---

This file is the single source of truth for how this repository works. Any AI
agent (or future human) working on this project should read this first.

## Project Overview

- Personal data-science learning journey: Python (imperative → functional →
  object-oriented) → PostgreSQL → Machine Learning (visualisation, cleaning,
  modelling).
- Authored by a single developer whose public identity is the initials
  **A.I.M** (the hardcoded `name = "A.I.M"` in several scripts is that
  personal signature, not placeholder text). The whole repo is his public
  portfolio.
- Two virtual environments, named per platform: `.venv-win/` is the Windows
  one (Python 3.14, `.venv-win/Scripts/python.exe`) and `.venv-wsl/` is the WSL/Linux
  one (Python 3.12, `.venv-wsl/bin/python`). Both are installed and both run the
  full suite; always invoke the interpreter explicitly rather than a bare
  `python`.
- All scripts live under `python/<paradigm>/<folder>/`. Tests live under
  `tests/<area>/` and mirror the source folders 1:1.
- `README.md` describes the full architecture; keep its tree and headers in
  sync when folders/files move.

## Year 2 Transition (2026/27)

- The personal data-science journey has moved into **Year 2 of the degree**
  (University of Reading, 2026/27): the repo's Python, PostgreSQL and ML work
  now feeds the taught modules below instead of standing alone.
- **Semester 1** (Mon 28 Sep 2026 – Thu 17 Dec 2026):
  `CS2DA` Data Structures and Algorithms, `CS2PP` Programming in Python,
  `CS2SE` Software Engineering & Professional Development.
- **Semester 2** (Mon 1 Feb 2027 – Fri 28 May 2027):
  `CS2AI` Artificial Intelligence, `CS2ON` Operating Systems and Computer
  Networking, `CS2SD` Software Systems Design.
- Full week-by-week plans and readiness gaps live in the standalone
  `YEAR2_SEMESTER1.md` and `YEAR2_SEMESTER2.md`, held in the private
  coursework repository under `university_courseworks/year2/modules/`; keep
  them in sync when the module briefings or term dates change.

## Career Direction

- Post-university ladder (owner's own plan): **Data Analyst -> Data Science
  -> ML / AI models & agentics**, exited on demonstrated capability rather
  than tenure (work experience is the main gap).
- Stage-by-stage exit criteria, the two risk habits (analyst plateau and
  maths depth) and a capability-based timeline are tracked in `NOTES.md`
  under `## Career Direction`.

## AI Collaboration Style

- **Level calibration:** the owner is early-intermediate — strong at writing
  standalone coursework-style scripts and following process, but test-infra
  internals (runpy, mocking, coverage) and metaprogramming are still being
  learned. Explain realistically; never overstate or condescend.
- **Explain "why" first, in plain English, then the code.** One concept per
  answer; if jargon is unavoidable, define it in one line. Simpler is better —
  no overcomplications or overengineering.
- **Multi-AI cross-auditing:** the owner uses Claude, Gemini and OpenCode
  together (same task and/or split by strength). Distinguish *fact* vs
  *heuristic* vs *opinion*, flag where other tools would plausibly disagree,
  and anchor every claim to repo ground truth (this file, the tests, and the
  results of the commands shown).
- **Verification culture:** show the exact command and its output for every
  change; always cite commands the owner can re-run themselves.
- **Multi-intent prompts are split before acting.** When one message bundles
  several different asks, name them explicitly and confirm the intended
  split before doing the work. If an intent is out of scope for OpenCode's
  role (for example, experimental Postgres work belongs to `postgresql/`),
  say so and defer rather than silently ignoring it.
- **Model-scoped review on multi-intent prompts:** when one of A.I.M's
  instructions bundles several intents, the model names each intent it has
  heard, picks the one it is scoped correctly for, and hands the remainder
  off using the model-scoped ranked fallback in §Free-tier model rotation,
  rather than blending them into one answer. If the split is genuinely
  unclear, the model asks one clarifying question before acting.
- **House style:** British English, SPaG-clean; comments explain *why* only
  (no new comments unless useful or explicitly requested), matching the
  one-line-statement-then-reason style already present. **Short vs block
  comments — this is binding, not a preference.** Two lines is the absolute
  maximum for `#`. A run of three or more consecutive `#` lines is wrong and
  becomes a `"""` block instead, in this exact shape, with the quotes alone
  on their own lines:

  ```python
  """
  Summary sentence on its own line.

  Further explanation, wrapped to roughly 80 columns, separated from the
  summary by one blank line.
  """
  ```

  A `"""` block is only legal where it stands as its own statement: at the top
  of a module or function as the real docstring, or mid-function as an
  explanatory block. It never opens and closes on the same line as its text.
  **End of file: exactly two trailing newlines** — the last line of code, one
  empty line, then EOF. Three reads as an accidental blank page. LF only;
  `.gitattributes` pins `* text=auto eol=lf`. Both byte invariants are enforced
  by `tests/test_scripts/test_data_files.py`.
  Single-line `#` comments are fine and preferred for one-liners; the limit
  applies to *consecutive* `#` lines only, so `# note` followed by unrelated
  code is unaffected. Inline trailing comments (`x = 5  # why`) are unaffected
  too — the rule governs standalone comment blocks. The rule applies to **every
  tracked `.py` file in the repository**, not only to newly written ones; the
  two standing exemptions are the frozen OOP lane (rule 1) and the marked CS1IP
  coursework (rule 8), which are named in the guard rather than left implicit.
  **AI-authored comments**
  (anything the agent writes to explain its own fix, not A.I.M's notes) must
  start with a
  `[AI-authored fix]` marker inside a `"""` block so they are instantly
  distinguishable from the owner's own comments. **British Standard English
  ALWAYS:** every agent-written word (docs, comments, replies, commit
  messages) must use British spelling and phrasing - e.g. organise, colour,
  behaviour, analyse, labelled - never Americanised forms (organize, color,
  behavior, analyze, labeled).
- **Rules always win:** never break the Project Rules below (frozen OOP lane,
  coverage caps, `transactions.py` CWD quirk, no comment stripping, `.env`).

### Prompt Format (owner -> agent)

For tasks (not one-off questions), give the agent a compact block:

Goal: <the outcome, not the method>
Files: <explicit paths or "everything under python/">
Constraints: <rules that must not break, e.g. frozen OOP lane, caps>
Verify: <tests to run + command, or "full suite before committing">
Explain: <plain English, why first, one concept per answer> (optional)

Example that mirrors how this repo actually worked:

Goal: Speed up the test suite without touching any teaching script.
Files: tests/ (TestModules class especially)
Constraints: python/ scripts stay frozen; no new comments unless asked
Verify: .venv-win/Scripts/python.exe -m pytest -q

Capitalisation does not change how the agent reads the prompt - use
normal sentence case and reserve ALL-CAPS for one or two critical words
(e.g. a single NOT). Specificity reduces misreading; shouting does not.

Misspellings in prose (e.g. "accoridngly", "out pytest") do not matter -
the agent reads intent, not exact letters. What DOES matter is precision
on identifiers the agent must resolve: file names, module/function/test
names, command flags and expected output strings. Those should be exact.

### Tool-choice recommendations (owner's assessment)

The owner runs Claude, Gemini and OpenCode (Big Pickle) on the same
task. Use each where it is strongest:

- Big Pickle / OpenCode: strongest at plan -> execute -> verify in one
  loop over the repo (reads files, edits, runs the pinned interpreter).
  Best default for multi-file repo tasks given a Goal/Files/Constraints
  block. Concise by default - add "full detail" when you want depth.
- Claude: fantastic for code queries, small fixes and debugging issues -
  its unique attribute is coding and programming. Use it when the ask
  is code-specific; ask it to critique or patch, not to re-design.
- Gemini: has the capability but is more general use - more generative
  and broad than Claude's code focus. Use it for research sweeps,
  long-context reading and open-ended ideas; treat its specific
  line-level claims as candidates to verify, not ground truth.

Shared weak spot to guard: all three pattern-match open prompts like
"make it better" and over-reach without constraints. The
Goal/Files/Constraints block exists precisely because of that - it is
not a formality.

### Free-tier model rotation (OpenCode)

The rotation's own documents live in **`agentic_models/`** — the file an
agent reads *before* a switch is `agentic_models/MODEL_ALLOWANCE.md`, holding
the route ceilings, the locally measured token usage and the allowance A.I.M
states from the console. The tables below stay here, beside the rules that use
them.

The fourteen free OpenCode models rotated are: Big Pickle Free,
Space Bunny Free, Nemotron 3.5 Lightning Free, Nemotron 3 Ultra
Free, Ling 3.0 Flash Fin Free, Ling 3.1 Flash Free, Muse Spark 1.3
Contributor Free, MiMo-V2.6-Flash Free, MiMo-V2.5 Free, LongCat
2.5 Preview Free, Fledge Alpha Free, Beam Free, SubQ
Savant 1.4 Free and Tinsel Alpha Free. Rotation is
selected in the OpenCode console, not from inside a conversation — an
agent cannot switch its own model mid-session.

An agent cannot reliably self-identify which model is processing a
conversation — do not trust a claim of the form "I am model X" made by
the agent itself. The same discipline applies regardless of model: give a
Goal/Files/Constraints block, and treat any model's line-level claims as
candidates to verify against the repo rather than ground truth.

#### What each model is for

The rotation is a habit, not a strategy, unless each model has a job. All
fourteen free models share one endpoint
(`https://opencode.ai/zen/v1/chat/completions`, provider
`@ai-sdk/openai-compatible`), so the choice is about context and strength,
not access. The limits below are OpenCode's own *route* limits, read from the
`opencode` provider entries in the `models.dev` registry
(`https://models.dev/api.json`, retrieved 7 October 2026 and re-checked
6 December 2026 for the two models added that day). They are given as
exact token counts because the rounded versions are ambiguous — 262,144 is
256K, not 262K. The underlying model's full window is often larger, but the
free route is what this project actually gets.

| Model | Route context | Route output | Plan mode — use for | Build mode — use for |
| --- | --- | --- | --- | --- |
| Big Pickle Free | 200,000 | 32,000 | Quick code review, pattern matching | Focused code review, spot checks |
| Space Bunny Free | 1,048,576 | 524,288 | Long-document reading, research synthesis | Large refactors spanning many files |
| Nemotron 3.5 Lightning Free | 262,144 | 262,144 | Medium-complexity analysis | Test writing, verification |
| Nemotron 3 Ultra Free | 1,000,000 | 128,000 | Complex multi-file analysis, architecture | Complex debugging, multi-step reasoning |
| Ling 3.0 Flash Fin Free | 262,144 | 32,768 | Quick answers, simple lookups | Quick fixes, single-file edits |
| Ling 3.1 Flash Free | 262,144 | 32,768 | Quick answers, simple lookups | Quick fixes, single-file edits |
| Muse Spark 1.3 Contributor Free | 1,048,576 | 131,072 | Debugging, root-cause analysis | Architecture design, trade-off analysis |
| MiMo-V2.6-Flash Free | 200,000 | 32,000 | Code generation, boilerplate | Commit messages, documentation |
| MiMo-V2.5 Free | 200,000 | 32,000 | Code generation, boilerplate | Commit messages, documentation |
| LongCat 2.5 Preview Free | 1,000,000 | 131,072 | Long-context refactors, image-heavy review | Complex debugging, multi-step reasoning |
| Beam Free | 1,048,576 | 131,072 | Long-context refactors, long-document reading | Complex debugging, multi-step reads |
| Fledge Alpha Free | 1,048,576 | 131,072 | Long-context refactors, code generation, multi-file agents | Complex debugging, multi-step reasoning |
| SubQ Savant 1.4 Free | 4,194,304 | 4,194,304 | Whole-repository reading where nothing may be dropped | Very large single-turn outputs, such as a whole-repository report |
| Tinsel Alpha Free | 1,048,576 | 524,288 | Multimodal review across image, video, audio and pdf | Large refactors whose patch must fit an untruncated 524,288 output |

Three rules of thumb follow from the table. A 256K model is the right tool for
a single-file edit — a 1M model costs more in tokens and latency for context
that is never used. A task should stay on one model across Plan and Build:
switching mid-task discards the analysis and pays for it twice. And the free
routes are not the models: MiMo-V2.6-Flash is served at 200,000 here and at
1,048,576 by every paid provider, so a context figure read off a model card
will not match what this project can actually use.

#### Simple repo work uses the cheapest adequate model

For mechanical Git and repo-ops work — `git status`, `git add`, `git commit`,
`git push`, `git pull`, branch syncs, lightweight PR wording, and simple
update scripts — do not default to the 1M context models. The default should
be the smallest model that fits the task: **Ling 3.1 Flash Free** or **Ling
3.0 Flash Fin Free** for the simple commands themselves, and **MiMo-V2.6-Flash
Free** for short commit-message or PR-summary drafting. Reserve **Space Bunny
Free**, **LongCat 2.5 Preview Free**, **Nemotron 3 Ultra Free**, and the other
large-window routes for architecture, multi-file refactors, root-cause
analysis, or deep repo review. In other words: a `_git add_` / `_git push_`
workflow is not a long-context problem, and the model should reflect that.

**The rotation has been over-used on two models.** A.I.M reached for Big
Pickle and Space Bunny by default, so both logged the most sessions without
earning the widest role. The correct reading of the table is that Big Pickle
is a *review* model, not a default builder: it is a 200K context model with
no independent identity, and the six models with genuinely large windows
(Nemotron 3 Ultra, Space Bunny, Muse Spark 1.3, LongCat 2.5 and Fledge Alpha
Free) are the ones suited to the repo's long files. Ling and
Nemotron 3.5 Lightning are the right answer for the small, mechanical work
that filled Big Pickle's column.

**Privacy is not uniform, and this is a public repository.** OpenCode's
privacy section (<https://opencode.ai/v2/docs/zen/>, checked 7 October 2026)
states a zero-retention default with named exceptions, so
which model is selected decides what leaves the machine. Space Bunny and
LongCat follow the zero-retention default. Big Pickle, Fledge Alpha Free,
MiMo-V2.6-Flash, MiMo-V2.5 Free and Ling 3.0 Flash Fin / Ling 3.1 Flash Free
may use free-period data to improve the
model. The two Nemotron free routes are NVIDIA *trial* endpoints: use is
logged and NVIDIA's terms say not to submit personal or confidential data.
Muse Spark 1.3 Contributor Free trades heavily discounted pricing for
permission to use prompts and completions to train future Meta models. Fledge
Alpha Free is now listed in that table — checked 7 October 2026 — as a
free-period data exception, so it is documented but not zero-retention. No
credentials or `.env` values belong in a prompt on any of them (rule 6).

**LongCat 2.5 Preview Free** is one of two free models confirmed on the
zero-retention default rather than an exception, alongside Space Bunny, and it
is free "for a limited time" with no published end date, so budget for the
window closing without warning. **Fledge Alpha Free** (released 1 October
2026) now appears in OpenCode's published pricing and privacy tables — checked
7 October 2026 — as a free-period data exception with a 1,048,576 context and
131,072 output on the free route; that it is *documented* removes the
earlier "treat as undocumented" caveat, but it is still not zero-retention.
**Ling 3.1 Flash Free** joined the same route over the same
week, a free-period data exception, and **MiMo-V2.5 Free** is the
second-generation free MiMo route (200,000 / 32,000) alongside MiMo-V2.6;
none of the three carry a zero-retention claim, so the two-model privacy list
is unchanged.

Free-tier stability is uneven. `nemotron-3-ultra-free`, `big-pickle` and
`fledge-alpha-free` have all thrown upstream errors — the last of those
surfaced as `Upstream request failed: Endpoint is unavailable.` on 2 October
2026 — and the tier as a whole is prone to timeouts, so a failing model is a
reason to switch, not a reason to retry.

#### Tokens and usage share, as published

The pre-flight needs two numbers per model that are not the same thing: what
the route will accept, and how much of the platform's traffic the model
actually carries. Both are snapshots, dated, and both move. Route limits come
from the `models.dev` registry (`https://models.dev/api.json`, retrieved
7 October 2026); traffic is OpenCode's own published weekly figure
(<https://opencode.ai/data/>, week ending 7 October 2026), expressed as a
share of the 144.879T tokens across the eighteen models that page lists.

| Model | Route context | Route output | Weekly tokens | Share of listed traffic |
| --- | --- | --- | --- | --- |
| Space Bunny Free | 1,048,576 | 524,288 | 53T | 36.6% |
| Muse Spark 1.3 Contributor Free | 1,048,576 | 131,072 | 33T | 22.8% |
| MiMo-V2.6-Flash Free | 200,000 | 32,000 | 10T | 6.9% |
| Nemotron 3 Ultra Free | 1,000,000 | 128,000 | 3.6T | 2.5% |
| LongCat 2.5 Preview Free | 1,000,000 | 131,072 | 2.1T | 1.4% |
| Fledge Alpha Free | 1,048,576 | 131,072 | 1.8T | 1.2% |
| Beam Free | 1,048,576 | 131,072 | not yet used | 0% |
| MiMo-V2.5 Free | 200,000 | 32,000 | 656B | 0.45% |
| Nemotron 3.5 Lightning Free | 262,144 | 262,144 | 412B | 0.28% |
| Ling 3.0 Flash Fin Free | 262,144 | 32,768 | below the published top-18 | unmeasured |
| Ling 3.1 Flash Free | 262,144 | 32,768 | below the published top-18 | unmeasured |
| Big Pickle Free | 200,000 | 32,000 | below the published top-18 | unmeasured |
| SubQ Savant 1.4 Free | 4,194,304 | 4,194,304 | below the published top-18 | unmeasured |
| Tinsel Alpha Free | 1,048,576 | 524,288 | below the published top-18 | unmeasured |

Three readings of that table matter more than the numbers themselves:

- **The rotation's own models are 72.2% of listed traffic**, so the rotation is
  not a fringe habit — but that figure is dominated by one model. Space Bunny
  alone is 36.6%, and DeepSeek models that are *not* rotated account for a
  further 25.4%, which says the free tier's popular choices are wider than
  the fourteen the rotation uses.
- **Popularity is not suitability.** Big Pickle is unmeasured on the same table
  where it has been the rotation's most-used model, because platform-wide
  traffic and this repo's needs are different questions.
- **Five entries have no measured share.** Ling 3.0 Flash Fin dropped out of
  the top-18 in the week just ended, Ling 3.1 Flash arrived after the
  cut, Big Pickle never charted, and the two models added on 6 December
  2026 postdate the published week entirely. "Unmeasured" is the honest
  cell; a percentage would be a guess.

#### Before each run: the pre-flight check

A model is selected before it starts, not after it fails. Three questions, in
order, and the third is the one that matters:

1. **Tokens.** Does the task fit the model's route limits — the context it can
   read and the output it can emit? A patch larger than the output ceiling is
   a truncated patch, so the ceiling decides before the task does. The ceilings
   for all fourteen models are tabulated in
   `agentic_models/MODEL_ALLOWANCE.md`.
2. **Percentage left.** How much of the day's or month's allowance is
   unspent? **Read `agentic_models/MODEL_ALLOWANCE.md` first.** Token usage is
   measurable locally via `opencode stats --models` and `opencode db`, but the
   remaining *percentage* is not: it lives in the OpenCode console, which no
   agent can read, so A.I.M states it and the agent records it in that file's
   "Allowance remaining" table. **An empty or stale row means this question has
   not been answered** — ask rather than assume, and treat an agent that claims
   it passed without a recorded number as having failed it.
3. **Applicability.** Is this the model's job at all — purpose and context
   budget both? **Correctness and context drive the choice; speed is the last
   consideration.** A faster model that answers from a narrower window is the
   wrong model for a long refactor, however quick it returns a first draft.

If the answer to (3) is no, hand off rather than continue — the ranked table
below is the mechanism, and the privacy override below it outranks it.

The pre-flight answers whether the model can carry the task. Rule 14 adds the
check that is easy to skip: before acting, the model reads the context to
confirm it is the right model for *this* task, in both Plan and Build mode,
and asks when the fit is suboptimal. The task-to-model mapping and effort
levels live in `agentic_models/TASK_MODEL_GUIDE.md`.

#### Pros, cons, and main purpose of each model

The table above says when to *pick* a model. This one says what each model is
*good and bad at*, because knowing a model's ceiling is what lets a model admit
a task is wrong for it. Limits are the route limits above; privacy and
stability notes are the verified facts recorded earlier on this page.

| Model | Main purpose | Main assets | Weaknesses | Corrected applied use |
| --- | --- | --- | --- | --- |
| Big Pickle Free | Focused code review and spot checks | Reliable pattern matching; smallest window in the rotation, so a review pass carries little context | Tied-smallest output ceiling (32,000); no published vendor, so no provenance; free-period data may train the model; has thrown upstream errors | Review only. Corrected from "default builder", which was the over-use the rotation records |
| Space Bunny Free | Long-document reading and large multi-file refactors | Largest window (1,048,576) and by far the largest output budget (524,288) in the rotation, so a long patch cannot be truncated; zero-retention | 38% of all published OpenCode traffic, so it is the default trap — heavy use is not the same as suitability; zero-retention does not make a prompt private when everyone else is on the same route | Large multi-file refactors and long-document reading. Corrected from "default for most build tasks", which is what made it the second over-used model |
| Nemotron 3.5 Lightning Free | Test writing, verification, medium-complexity analysis | Its output ceiling equals its window (262,144), so it can emit a long test file or a long report in one turn without truncating | Mid-sized window, so a whole-repo read is out of reach; NVIDIA *trial* endpoint that logs use, so nothing personal or confidential; a logged endpoint is the wrong choice for a private prompt | Test writing and verification, and the mechanical work that filled Big Pickle's column. Corrected from "medium-complexity analysis", which understated its output ceiling |
| Nemotron 3 Ultra Free | Complex debugging, root-cause analysis, multi-step reasoning | 1,000,000 window for whole-repo reasoning, and built for hard multi-step problems | Smallest output ceiling of the large-window models (128,000, well below its own window), so a huge single response will not fit; NVIDIA *trial* endpoint that logs use; already known to throw upstream errors and time out | Whole-repo debugging and architecture. Corrected from "complex debugging", which did not name the output ceiling that disqualifies it for patch-writing |
| Ling 3.0 Flash Fin Free | Quick fixes, single-file edits, small lookups | Fast and cheap for small, well-specified edits; adequate reasoning support | One of the smallest output ceilings (32,768), and the smallest of the 256K models; named for a finance specialisation, so it is not the obvious first choice for general code reasoning; free-period data may train the model; dropped out of the published traffic ranking in the week ending 7 Oct 2026 | Single-file edits and small lookups. Corrected from a general "quick answers" default, which was never earned |
| Ling 3.1 Flash Free | Quick fixes, single-file edits, small lookups | Same 256K shape as Ling 3.0 Flash Fin, so the same cheap-fit profile for small well-specified edits | One of the smallest output ceilings (32,768); free-period data may train the model; no published traffic yet, so no evidence of scale | Single-file edits and small lookups. Corrected from the general "quick answers" default that was never earned |
| Muse Spark 1.3 Contributor Free | Root-cause debugging, architecture and trade-off analysis | Largest window in the rotation (1,048,576) alongside Space Bunny, and the model to reach for when the answer is "why does this break"; 21% of published traffic, so it is proven at scale | Explicitly trades prompts and completions for training future Meta models, which is the wrong trade on a public repo; 131,072 output ceiling, under a fifth of Space Bunny's; the least private of the eleven | Root-cause analysis and architecture, accepting the training trade. Corrected from "debugging" alone, which ignored what it costs privacy-wise |
| MiMo-V2.6-Flash Free | Boilerplate, documentation, commit messages | A 200,000 window is ample for a docs or commit-message task, and it is one of the cheapest routes to hand repetitive generation to | Tied-smallest window and output (200,000 / 32,000) in the rotation, despite the same release being 1,048,576 on paid routes; free-period data may train the model; weak choice for anything needing careful reasoning | Boilerplate, docs and commit messages only. Corrected from "code generation", which invited it onto work its 32,000 output ceiling cannot finish |
| MiMo-V2.5 Free | Boilerplate, documentation, commit messages | The second-generation MiMo free route, cheaper and older than V2.6; a 200,000 window is still ample for mechanical work | Same tied-smallest window and output (200,000 / 32,000) as V2.6; free-period data may train the model; no distinguishing strength over V2.6 for this repo's needs | Boilerplate, docs and commit messages only. Corrected from a separate niche to "either route does the same jar", so pick on availability, not loyalty |
| Beam Free | Long-context refactors, long-document reading, multi-step reads | 1,048,576 window and 131,072 output on the free route, the same shape as Fledge Alpha, so it is a wide-context option on the shared free endpoint | No measured usage, no published index and no verified retention default: added to the rotation on 17 October 2026 and not yet exercised, so it is the one row here whose weaknesses are stated as unknowns rather than findings | Corrected use: none yet. Its route limits were read from the models.dev registry entry and nothing about its behaviour has been observed, so it is held as an untested alternative to Space Bunny rather than a replacement for it |
| LongCat 2.5 Preview Free | Long-context refactors, image-heavy review, complex debugging | 1,000,000 window; zero-retention, so the safer large-window option; released 25 September 2026 | A "Preview" build released 25 September 2026 with no published end date to its free period, so both its behaviour and its availability can change without notice | Long-context work where retention matters. Corrected from "the only zero-retention model", which was wrong — Space Bunny is too |
| Fledge Alpha Free | Long-context refactors, code generation, multi-file agents | Free on the same endpoint; 1,048,576 context and 131,072 output on the free route; multimodal input (text and image); now documented in OpenCode's pricing and privacy tables, checked 7 October 2026 | Released 1 October 2026 and a free-period data exception, so not zero-retention; has already thrown `Endpoint is unavailable` | Long-context and multi-file agent work, provisional. Corrected from "undocumented" to "documented but not zero-retention" on the 7 October check |
| SubQ Savant 1.4 Free | Whole-repository reading and very large single-turn outputs | Largest route window and output ceiling in the rotation by a factor of four (4,194,304 / 4,194,304), so neither the reading nor the reply is truncated; accepts image and pdf input | Released 4 December 2026 as a *beta*, so behaviour and availability can change without notice; no measured usage and no verified retention default, so its weaknesses here are unknowns rather than findings | Whole-repository reading and oversized outputs, provisional. Corrected on arrival from "the biggest window wins" to an untested alternative, because nothing about its behaviour has been observed |
| Tinsel Alpha Free | Multimodal review, and large refactors that need a full-size patch | 1,048,576 window with a 524,288 output ceiling - the same shape as Space Bunny - and the widest input support in the rotation: text, image, video, audio and pdf | Released 4 December 2026 with no measured usage, no published traffic and no verified retention default, so it is an untested row rather than a proven one | Multimodal review and large refactors, provisional. Corrected on arrival from "another 1M generalist" to the multimodal role its input support actually distinguishes |

#### If the task is wrong for the model you are on: hand off, do not force it

**A model that judges the task to be outside its ability must say so and hand
the task off, rather than producing a mediocre answer that looks like an
answer.** This is the same rule as "treat a claim as a candidate, not ground
truth", applied to the model's own capability. The cost of a wrong-model answer
is a plausible patch that fails a guard three steps later, which is more
expensive here than an honest hand-off.

When declining, name **three other models in ranked order, best first**, and
give the reason in one line each. The ranking is the part that matters: a list
of eight names is noise, a ranked three is a decision A.I.M can act on without
researching.

An agent **cannot switch models mid-session** — selection happens in the
OpenCode console. So a hand-off is a *request*, not a switch, and the correct
form is to stop and say which model should take over next, not to keep working
in the same turn hoping the switch happens.

The hand-off table below is the default. Read it as a ranked fallback for
*fit*, then apply the privacy override that follows it.

| If you are on | Decline and recommend, best first |
| --- | --- |
| **Big Pickle Free** | 1. Ling 3.0 Flash Fin Free — small, fast, for a single-file edit. 2. Nemotron 3.5 Lightning Free — for test writing and verification. 3. Space Bunny Free — when the task genuinely needs a long document or a multi-file refactor |
| **Space Bunny Free** | 1. Ling 3.0 Flash Fin Free — when the task is one small edit and a 1M window is overkill. 2. Big Pickle Free — when all that is needed is a review pass, with no edits. 3. Nemotron 3 Ultra Free — when the problem is hard reasoning rather than volume |
| **Nemotron 3.5 Lightning Free** | 1. Nemotron 3 Ultra Free — for deeper reasoning on a wider window. 2. Space Bunny Free — when the work needs a window above 262,144. 3. Muse Spark 1.3 Contributor Free — for root-cause work that needs a wide window |
| **Nemotron 3 Ultra Free** | 1. Space Bunny Free — same 1M class, larger output ceiling, and zero-retention. 2. LongCat 2.5 Preview Free — the other 1M, zero-retention option. 3. Muse Spark 1.3 Contributor Free — when the tradeoff is reasoning depth and the prompt is not sensitive |
| **Ling 3.0 Flash Fin Free** | 1. Big Pickle Free — for a review pass rather than an edit. 2. Nemotron 3.5 Lightning Free — when the output must be long. 3. Nemotron 3 Ultra Free — when the task is real reasoning rather than a mechanical fix |
| **Ling 3.1 Flash Free** | 1. Big Pickle Free — for a review pass rather than an edit. 2. Nemotron 3.5 Lightning Free — when the output must be long. 3. Nemotron 3 Ultra Free — when the task is real reasoning rather than a mechanical fix |
| **Muse Spark 1.3 Contributor Free** | 1. Space Bunny Free — same 1M window, zero-retention, so the right default on a public repo. 2. LongCat 2.5 Preview Free — the other zero-retention 1M option. 3. Nemotron 3 Ultra Free — for reasoning depth, accepting a logged trial endpoint |
| **MiMo-V2.6-Flash Free** | 1. Ling 3.0 Flash Fin Free — another cheap route for small mechanical work. 2. Big Pickle Free — when a review, not a rewrite, is wanted. 3. Nemotron 3.5 Lightning Free — when the task needs care rather than boilerplate |
| **MiMo-V2.5 Free** | 1. MiMo-V2.6-Flash Free — the identical window with one more generation of polish. 2. Ling 3.0 Flash Fin Free — another cheap route for small mechanical work. 3. Nemotron 3.5 Lightning Free — when the task needs care rather than boilerplate |
| **LongCat 2.5 Preview Free** | 1. Space Bunny Free — the mature alternative in the same 1M, zero-retention class. 2. Nemotron 3 Ultra Free — for reasoning-heavy debugging. 3. Muse Spark 1.3 Contributor Free — for architecture work where the preview build is not trusted |
| **Beam Free** | 1. Space Bunny Free — the mature 1M alternative with the larger 524,288 output. 2. Fledge Alpha Free — the identical window. 3. Muse Spark 1.3 Contributor Free — for root-cause work. |
| **Fledge Alpha Free** | 1. Space Bunny Free — the mature 1M alternative. 2. LongCat 2.5 Preview Free — the zero-retention 1M option. 3. Muse Spark 1.3 Contributor Free — for reasoning depth, accepting the Meta training trade |
| **SubQ Savant 1.4 Free** | 1. Space Bunny Free — when a proven 1M route is wanted rather than an untested 4M one. 2. Nemotron 3 Ultra Free — when the problem is hard reasoning rather than volume. 3. Big Pickle Free — for a review pass instead of a whole-repository read |
| **Tinsel Alpha Free** | 1. Space Bunny Free — the proven 1M route with the same 524,288 output ceiling. 2. Muse Spark 1.3 Contributor Free — when the task is root-cause analysis rather than multimodal review. 3. Nemotron 3.5 Lightning Free — when the task is test writing and verification |

**Privacy overrides the ranking.** If the prompt contains anything personal,
confidential, or credential-bearing — a `.env` value, an API key, an email
address, a university identifier — then only the two zero-retention models are
eligible, whatever the table above says: **Space Bunny Free** and **LongCat 2.5
Preview Free**. Every other route is out: the two Nemotrons are logged trial
endpoints, Muse Spark trains future Meta models on prompts, and Big Pickle,
Fledge Alpha Free, both MiMos and both Lings may train on
free-period data. In that case recommend Space Bunny first and LongCat
second, and say plainly that the reason is retention, not fit. Rule 6 already
forbids putting `.env` in a prompt on any model; this is the second line of
defence.

**A hand-off needs a reason and a check, not just a name.** The useful form is
one line of decline, the three ranked models, and what has *not* been done yet:

> This is a 1M-window refactor across `tests/` and `python/` and my output
> ceiling is 128,000, so I would truncate the patch. Handing off: 1. Space Bunny
> Free — same 1M, zero-retention, 524,288 output; 2. LongCat 2.5 Preview Free —
> the other 1M option; 3. Muse Spark 1.3 Contributor Free — if the depth matters
> more than retention. Nothing has been edited yet; the full suite is green as
> of the last commit.

Declining is not a reason to stop verifying. If the model hands off mid-task, it
still leaves the tree in a known state and still states which command proves
it — the hand-off is a change of model, not a surrender of the discipline that
makes the answer trustworthy.

#### Independent capability evidence (retrieved 8 October 2026)

The tables above are OpenCode's *route* figures. The figures below are
*capability* figures measured by other people, and they answer pre-flight
question three (applicability) with evidence rather than with a preference.
Three rules govern how they are read here, and they are the same three the
section 4.3 research is held to:

- **A benchmark is a benchmark, not a verdict.** Vendor-run rows (NVIDIA, Meta,
  Xiaomi, Meituan) are labelled as such. A vendor harness, a vendor grader and
  a different reasoning tier are three ways of producing a number that looks
  like a comparison without being one.
- **Index versions are not comparable with each other.** Artificial Analysis
  rescores its index when it revises it, so a figure from v4.1 and a figure
  from v4.2 are different scales. Each figure below names the snapshot it came
  from.
- **A stealth model has no index at all.** Big Pickle Free, Space Bunny Free
  and Fledge Alpha Free are anonymised, so no Artificial Analysis page exists
  for any of them. The only like-for-like comparison of the three is one
  reviewer's own battery, and it is labelled as such.

**Independently measured intelligence** (Artificial Analysis Intelligence Index,
by snapshot):

| Model | Index | Snapshot | Note |
| --- | --- | --- | --- |
| Muse Spark 1.3 Contributor Free | 62 (#6 of 636) | v4.1.1, `max` reasoning | The `max` tier was gated at launch; the shipping tier is `xhigh` |
| Muse Spark 1.3 Contributor Free | 52–53 | v4.2, `xhigh` / `max` | Honest figure for what actually ships; index v4.2 added private held-out weighting |
| Nemotron 3 Ultra Free | 47.7 (NVFP4) / 48.2 (BF16) | release-day, v4.1 | Leading US open-weights model at release |
| Nemotron 3 Ultra Free | 38 | v4.1.1 model page | Same model, later index build — the gap is the index, not the model |
| Ling 3.0 Flash Fin Free | 23 (22.6 on OpenRouter) | v4.3 | Above its own generalist parent (21); finance-specialised, not general-purpose |
| Big Pickle Free, Space Bunny Free, Fledge Alpha Free | none | — | Stealth models; no index exists, so no figure can honestly be given |

**Best measured by use case**, each from the sources named:

| Use case | Order of preference, on external evidence |
| --- | --- |
| Coding / software engineering | Muse Spark 1.3 (DeepSWE 75.4, Terminal-Bench 2.1 88.8, SWE-Atlas 59.4) → Fledge Alpha Free (Terminal-Bench 79, SciCode 52, SWE-Mini 75) → Space Bunny Free (SWE-Mini 75) → Nemotron 3 Ultra Free (SWE-Bench Verified 71.9) |
| Knowledge / factual accuracy | Big Pickle Free (Omniscience +43, HLE 38, 0 unanswered of 100) → Nemotron 3 Ultra Free (strong formal reasoning, 70–79% non-hallucination) → Muse Spark 1.3 |
| Agentic / multi-step tool use | Nemotron 3 Ultra Free (PinchBench 90, TauBench avg 70.9) → Space Bunny Free → Fledge Alpha Free → MiMo-V2.6-Flash Free (strong on routine automation, weak on recovery) |
| Long context (1M) | Muse Spark 1.3 (MRCR 98.5 / 98.1) → Nemotron 3 Ultra Free (RULER at 1M 94.7) → Space Bunny Free → LongCat 2.5 Preview Free (no published benchmarks) |
| Speed | Nemotron 3.5 Lightning Free (~670 tok/s, 3B active) → Nemotron 3 Ultra Free (400+ tok/s) → Space Bunny Free (~90–94 tok/s) → Fledge Alpha Free (~61 tok/s) |
| Finance-specific | Ling 3.0 Flash Fin Free, and it is the only one: Finance & Accounting Index 24, MIT weights, source-grounded retrieval |
| Multimodal input | Space Bunny Free and LongCat 2.5 Preview Free (text, image, video, zero-retention) → Muse Spark 1.3 → MiMo-V2.6-Flash Free (text, image, audio, video) |

**What this changes about the rotation.** Three corrections the tables above did
not carry, because none of them is an OpenCode figure:

- **Nemotron 3 Ultra Free is a stronger model than its route implies.** The
  free route caps it at 128,000 output against a 1,000,000 window, which reads
  as a weak model. On capability it is the second-strongest route here and the
  fastest large-window one, so the ceiling is the limit to plan around, not the
  ceiling to judge it by.
- **Fledge Alpha Free is a coding model, explicitly not a factual one.** Its
  Omniscience index is the only negative one measured (−5: 37 right, 42 wrong,
  67% hallucination). The rule that follows is specific — never let it state a
  fact, a version number, or a file path that has not been read.
- **Big Pickle Free is the knowledge model of the rotation, which the pick-a-model
  table never claimed.** Its corrected use is "review only"; the external
  evidence supports that and adds the reason (it answered every question in the
  battery, so it is the route to use when a question must be answered rather
  than escalated).

**One result worth stating plainly, because it is the counterweight to all of
the above.** A single independent review ran Big Pickle Free, Space Bunny Free
and Fledge Alpha Free through five benchmarks (254 items each) against two
*paid* references on the same gateway: **none of the three free stealth models
beat the cheapest paid reference on agent work.** DeepSeek V4.1 Flash solved
14/14 on Terminal-Bench and 17/20 on SWE-Mini, more than any free route, and
cost less than two of the three. Big Pickle was the only model — free or paid —
to beat both references on knowledge. The correct reading is therefore that the
free tier is good value and specifically useful, not that it is competitive with
a paid route on agentic work.

**Stability and provenance notes, from the same sources:**

- `nemotron-3-ultra-free`, `big-pickle` and `fledge-alpha-free` have all thrown
  upstream errors; a switch is the response, not a retry.
- LongCat 2.5 Preview Free has **no published benchmark of any kind**. Its
  family's last published figure is LongCat-2.0's 59.5 on SWE-bench Pro, and
  that does not transfer. Meituan described the free window as "two weeks" on
  26 September, which puts its end around 10 October 2026.
- MiMo-V2.6-Flash Free replaced MiMo v2.5 in place on some routes; the old
  identifier is documented as working until 23 October 2026, so a route that
  "silently changed" is the vendor's substitution rather than a fault.
- One community report describes Big Pickle Free as switching behaviour
  mid-task. That is a single unverified report and is recorded as a
  possibility, not a fact.

**Sources, all retrieved 8 October 2026:**

- Artificial Analysis model pages and index articles — `artificialanalysis.ai`
  (Muse Spark 1.3, Nemotron 3 Ultra, Ling-3.0-flash-Fin, MiMo-V2.6).
- Fellipe Soares' independent stealth-model battery, 2 and 4 October 2026 —
  `fellipesoares.com.br` (the five-benchmark comparison and the 15-run
  bug-fix battery; the only like-for-like evidence for the three stealth
  routes).
- NVIDIA's release material and open-weights model card — `research.nvidia.com`
  and `huggingface.co/nvidia` (RULER, SWE-Bench Verified, throughput).
- Meta's Muse Spark 1.3 announcement with its own four-model scorecard, plus the
  independent Artificial Analysis rescore that followed it two days later.
- Meituan's LongCat platform changelog and model documentation.
- OpenRouter model pages for provider-side route behaviour, context limits and
  throughput.

## Buffy (Freebuff) fallback — models, inputs and thinking levels

**When to use this.** When OpenCode's free usage times out, the task runs here.
Freebuff model selection happens in the picker under the composer (**Auto** is
the default; **Advanced Mode** shows every row), not from inside a
conversation. Read this before choosing a model or a thinking level.

**Retrieved 27 December 2026** from the Freebuff docs
(<https://docs.freebuff.page>: `/models`, `/free`, `/plans-and-allowances`,
`/faq`; and `https://freebuff.com/pricing`) and the public source at HEAD
(`CodebuffAI/freebuff`: `freebuff-models.ts`, `reasoning-effort.ts`,
`freebuff-model-presets.ts`, `freebuff-model-picker.ts`,
`freebuff-cost-ladder.ts`, `freebuff-hours.ts`, `freebuff-session.ts`,
`freebuff-model-catalog.ts`). The picker is the authority for the account;
rows and promotions change.

**Web read, not a local npm install.** The catalog was read over the web from
the public docs and GitHub source at HEAD, not by installing the `freebuff`
package with npm. The question is what the catalog and its ladders document,
not how the CLI runs, so a web read is current and adds no dependency to this
repository. Install the package locally only when the CLI itself must run or
the shipped version has to be checked.

### What the levels mean

Freebuff calls them **thinking levels** (reasoning effort). The shared
vocabulary is `minimal` → `low` → `medium` → `high` → `xhigh` → `max` →
`ultra`, and the order is a ceiling, not a promise: a model offers only its own
ladder, and a request above it clamps down to the nearest lower rung. Not every
rung reaches every model; `ultra` exists only for local CLI harnesses and
ChatGPT plan routes, never for a Freebuff-pool row.

| Rung | Picker label | What the model does | Use for |
| --- | --- | --- | --- |
| `minimal` | **Instant** | DeepSeek V4 only: thinking off, quickest reply | Syntax sorting, typos, renames, one-line fixes and simple questions |
| `low` | Low (DeepSeek V4 shows **Balanced**) | Light thinking | Small well-specified edits, boilerplate, commit or doc text |
| `medium` | **Balanced** | Thinks the task through; the usual middle stop | Routine coding, tests and small reviews |
| `high` | High | Deeper thinking; the usual default where offered | Multi-file edits, reviews and targeted debugging |
| `xhigh` | Extra high | More reasoning again | Hard bugs, root-cause tracing and tricky logic |
| `max` | **Max** | Most reasoning, slowest reply | Architecture, large refactors and comprehensive prompts |
| `ultra` | Ultra | Not offered on the Freebuff pool | — |

Rules the source enforces:

- **Defaults.** Default reasoning is `high` unless the row states otherwise:
  DeepSeek V4.1 Flash defaults to `low`; Gemini 4 Argon and both GPT-6.1 rows
  default to `medium`; DeepSeek's ladder has no `medium`.
- **DeepSeek V4's naming.** Its ladder is `minimal` / `low` / `high` / `max`,
  shown as Instant / Balanced / High / Max: `minimal` sends thinking off, while
  `low` still thinks.
- **Presets (one-model / simple picker).** **Instant** = light reasoning,
  quickest replies, good for small edits and questions; **Default** = thinks
  the task through, best for most work; **Max** = the most reasoning, slowest
  replies, for hard bugs and large changes. Summary: "Instant answers quickest;
  Max thinks longest."
- **Full-access slider.** Instant and Balanced = DeepSeek V4.1 Flash at `low`
  (Balanced changed from `high` on 17 December 2026); Powerful = at `max`.
- **Variants ×1, ×2, ×3** in the picker are the model's cost in hours, not a
  speed setting. Limited access can use ×1 and ×2; full access adds ×3.
- **Mobile** apps hide the picker and use the default.

### Presets, access tiers and daily hours

The picker preset maps to a model per access tier (`freebuff-model-presets.ts`,
`freebuff-model-picker.ts`, `freebuff-cost-ladder.ts`):

| Picker stop | Full access | Limited access |
| --- | --- | --- |
| Instant | DeepSeek V4.1 Flash at `low` | DeepSeek V4.1 Flash Slow, or a zero-priced free row |
| Balanced | DeepSeek V4.1 Flash at `low` | DeepSeek V4.1 Flash Slow, or a zero-priced free row |
| Powerful | DeepSeek V4.1 Flash at `max` | DeepSeek V4.1 Flash at `high`, or Muse Spark 1.3 for a subscriber or a balance of 100 freebucks or more |

- **Chat mode.** Balanced is DeepSeek V4.1 Flash Slow at every tier.
- **Hybrid picker for new free accounts.** The account default shows as
  **Powerful** behind one switch and steps to Balanced, then Free, as the
  daily hours are spent. The server sets the thresholds.
- **Daily hours.** One pool per account, refilled at midnight local time, with
  no carry-over to the next day.
- **Free plan hours.** United States 30; United Kingdom, Canada and Australia
  21; France, Spain and Italy 12; other regions 5; VPN or proxy 4. The 5- and
  4-hour tiers give limited access.
- **Paid plan hours (full / limited).** Starter 50 / 21; Plus 80 / 40; Pro
  130 / 70.
- **Session.** One session is one hour on one model. Hours come from the daily
  pool first, then the wallet. The unused part of a session returns to the
  pool. Only one session runs at a time.
- **Free rows (0 hours).** Beam 1.0, Glyph Cluster and Nemotron 3.5 Lightning,
  plus zero-priced Solar promotions while offered.

### Models and inputs (catalog snapshot)

| Model | Inputs | Context | Thinking levels | Access | Best for |
| --- | --- | --- | --- | --- | --- |
| DeepSeek V4.1 Flash | text, image | 1,048,576 | Instant, Balanced, High, Max (`minimal`, `low`, `high`, `max`) | Free unlimited; may train on data | Default all-rounder; 1M reading; images; Instant for simple edits |
| MiMo v2.6 Flash Fast | text, image | 131,072 fallback (no observed limit recorded) | fixed, no ladder | Free unlimited; service data use | Boilerplate, docs, commit text and short image questions; not a long-patch or fallback default |
| GLM 5.3 Flash | text, image | 1,000,000 | Low, High (default High) | Free unlimited; retired from the catalog 6 Nov 2026, kept for saved picks | Deep reasoning with images when the row is offered |
| Muse Spark 1.3 | text only | 1,000,000 | Low, Balanced, High (default High) | Free unlimited; trains on data | Debugging and architecture; no images |
| Solar Pro 4 | text only | 500,000 | fixed | Limited-time free promotion; may train | Long text tasks; text only |
| Solar Mini 4.5 | text only | 500,000 | fixed | Limited-time free promotion; may train | Fast light text tasks; text only |
| GPT-6 Luna | text, image, file | 1,000,000 | Low, Balanced, High, Extra high (default High) | Premium | Strong all-round with images |
| Gemini 4 Argon | text, image, file, audio, video | 1,000,000 | Low, Balanced, High (default Balanced) | Premium | Widest input variety: images, audio, video and files |
| GPT-6.1 Terra | text, image, file | 1,000,000 | Low, Balanced, High (default Balanced) | Premium; 2 sessions a day | Hard tasks over a longer run |
| GPT-6.1 Sol | text, image, file | 1,000,000 | Low, Balanced, High (default Balanced) | Premium; 1 session a day | Hardest one-shot tasks |
| Gemini 3.8 Flash | text, image, file | 1,000,000 | High only (fixed) | Premium; leaving soon | 1M-context reading with images |

The README also lists free experimental rows — Beam 1.0, Glyph Cluster and
Nemotron 3.5 Lightning (256K context) — and a Fast variant of DeepSeek V4.1
Flash (1M context). The picker decides which appear for the account.

### Task → model and level

| Task | Model suggestion | Level |
| --- | --- | --- |
| Syntax error, typo, rename, one-line fix | DeepSeek V4.1 Flash or MiMo v2.6 Flash Fast | Instant |
| Boilerplate, docstring, commit message | MiMo v2.6 Flash Fast | fixed |
| Single-file edit or lookup | DeepSeek V4.1 Flash | Balanced |
| Routine coding, tests, small review | DeepSeek V4.1 Flash | High (default) |
| Screenshot or image question | DeepSeek V4.1 Flash (free) or GPT-6 Luna / Gemini 4 Argon (premium) | Balanced–High |
| Audio, video or mixed files | Gemini 4 Argon, or another multimodal premium row | Balanced–High |
| Long-document or whole-repo read | DeepSeek V4.1 Flash or Muse Spark 1.3 (1M) | High |
| Hard bug, root cause, architecture, large change | GLM 5.3 Flash or Muse Spark 1.3 (free), or a premium reasoning row | Max where offered; High otherwise |

**Privacy.** On Freebuff, DeepSeek V4.1 Flash, Solar Pro 4, Solar Mini 4.5 and
Muse Spark 1.3 are marked `training`; MiMo v2.6 Flash Fast, GLM 5.3 Flash,
GPT-6 Luna, Gemini 4 Argon, Gemini 3.8 Flash and both GPT-6.1 rows are marked
`service`. Freebuff's own privacy notice also says messages, agent traces and
files may be analysed to personalise ads and train ad models. Rule 6 still
applies: never put `.env` values, keys or personal data in a prompt. Prefer a
`service` row for private work, and state why when doing so.

**Cost of thinking.** Higher levels spend more time and more hours per reply.
Pick the lowest level that solves the task, as `TASK_MODEL_GUIDE.md` §4 says
for OpenCode. Do not spend Max on syntax work.

## Ollama local tier — models, settings and commands

**When to use this.** When a task should not leave the machine — private
material, offline work, or a small job not worth a cloud route — the local
Ollama tier takes it. It is configured in `~/.config/opencode/opencode.json`
as provider `ollama` (`@ai-sdk/openai-compatible`, base URL
`http://localhost:11434/v1`), separate from the Freebuff picker above: the
two never substitute for each other, and Freebuff documents no Ollama
content at all (checked 25 December 2026).

**Verified against the machine 25 December 2026:** Ollama 0.40.25 serving
on `localhost:11434`; nine models installed; AMD Radeon iGPU, 13.9 GB
shared RAM, no NVIDIA card. The full record — the model table with
capabilities and native context, the API surfaces, the command set, and the
task-to-model matrix with the exact setting and a refined prompt per row —
lives in **`agentic_models/OLLAMA.md`**. Read that file before routing a
task here; this section is the entry point, not the reference.

The three facts that change what a task can do:

- **Context.** Ollama allocates 4k by default under 24 GiB VRAM (this
  machine); OpenCode needs 64k or higher. Raise it with the app slider or
  `OLLAMA_CONTEXT_LENGTH=64000 ollama serve` — **not yet set on this
  machine as of 25 December 2026**. The three qwen2.5-coder rows cap at
  32,768 natively, below that floor, so they are scratch rows rather than
  long-context ones.
- **Thinking.** The `think` field (`true` / `false` / `null`, or a named
  level read from `/api/show`) exists on four rows only:
  `deepseek-r1:8b`, `qwen3.5:9b`, `gemma4:e4b` and `gemma4:12b`. Sending it
  elsewhere means nothing.
- **Capabilities.** Vision needs qwen3.5 or a gemma4 row; audio needs a
  gemma4 row; embeddings go through `nomic-embed-text` and `/api/embed`,
  never `/api/chat`.

**Routing discipline (binding, all tiers).** Before a task runs — local,
OpenCode or Freebuff — state three things or hand the task to a better row:
the **exact model** (full tag such as `qwen3.5:9b`, never "the local
model"), the **exact setting** (the `think` value and context length here;
the effort level on a cloud route), and a **refined prompt** in the
repository's Goal / Files / Constraints / Verify shape. If a more
appropriate model exists for the task, either switch to it automatically —
local rows are free, offline and interchangeable — or state that model with
its exact setting and its refined prompt so the task is re-sent properly
rather than merely completed. A task that goes through on the default row
without this statement is a routing failure even when the answer looks
right.

## Running Things

| Task | Command |
| --- | --- |
| Run the full test suite | `.venv-win/Scripts/python.exe -m pytest` |
| Run one test folder | `.venv-win/Scripts/python.exe -m pytest tests/test_imperative_programming/` |
| Run one test file | `.venv-win/Scripts/python.exe -m pytest tests/test_imperative_programming/test_unit_and_format_converters.py` |
| Coverage report (term + missing lines + branch) | `.venv-win/Scripts/python.exe -m pytest --cov --cov-report=term-missing` |
| Coverage scope limited to `python/` | `.venv-win/Scripts/python.exe -m pytest --cov=python` |
| Clickable HTML coverage report | `.venv-win/Scripts/python.exe -m pytest --cov=python --cov-report=html` (writes to ignored `htmlcov/`) |
| Interactive project tree + benchmark | `.venv-win/Scripts/python.exe scripts/execution_time.py` |
| Project tree in non-interactive `--all` mode | `.venv-win/Scripts/python.exe scripts/execution_time.py --all` |
| Repo hygiene guards (CWD artefacts stay ignored) | `.venv-win/Scripts/python.exe -m pytest tests/test_scripts/test_repo_hygiene.py` |

> Prefer the Windows .venv-wsl python (`.venv-win/Scripts/python.exe`), NOT a plain
> `python` / `python3` — the repo is pinned to that interpreter.

### Running the suite on Linux (WSL)

There are two environments, named for the platform they serve, and both run
the suite:

| Platform | Environment | Interpreter | Result |
| --- | --- | --- | --- |
| Windows | `.venv-win/` | `.venv-win/Scripts/python.exe` (3.14.5) | 1634 passed |
| WSL/Linux | `.venv-wsl/` | `.venv-wsl/bin/python` (3.12.3) | 1634 passed (1634 collected) |

The documented suite size (1634) is the same on both platforms: it is what
each collects, and what each full run reports. The WSL run now has no skip
either: on 24 December 2026 the Backup green check gained a REST fallback
for machines without `gh`, so both platforms pass all 1634 cases. The full
run under WSL on 11
December 2026 passed 1581 with one registered skip, which is the Backup
green check finding no `gh` on that side; the full run on Windows passed
1582 the same day, re-verified later on 11 December 2026 at 1582 passed in
127.48s and again through the CI coverage entry point at 1582 passed in
145.6s. Smart App Control on this machine had begun blocking scikit-learn's
`_csr_polynomial_expansion` extension that afternoon, aborting collection
before a single test runs - a machine policy rather than a repository
defect: the file is unsigned, the block follows its bytes rather than its
path, and every other extension in the environment still loads. The block
lifted the same afternoon with no intervention recorded here, and the full
Windows run passed immediately after, so the incident is history rather
than a standing caveat. Earlier Linux runs were smaller
because twelve cases skipped for a platform limitation; those skips were
removed at the root cause rather than tolerated. A minimal tkinter stub used
to let modules that import tkinter load on a machine without it (Debian and
Ubuntu package it as `python3-tk`, not as a pip dependency), and
`file_reader.py` and `generator.py` now resolve their data paths relative to
the repository, so the cases that need them run on Linux too. That stub lived
in the assessed coursework's own suite, which moved to the private coursework
repository on 2 December 2026 with the rest of that tree, so the total now
counts `tests/` alone on both platforms.

If you rename or move either environment, rewrite the absolute shebangs in
`.venv-wsl/bin/*` and the `VIRTUAL_ENV` lines in the activate scripts — a moved
virtualenv otherwise keeps working through `bin/python` while every console
script in it fails.

### VS Code terminal auto-activation

- **Windows**: VS Code auto-activates `.venv-win` because
  `python.defaultInterpreterPath` points at it. Verify with
  `python -c "import sys; print(sys.executable)"` — it must print a path
  inside `.venv-win/Scripts/`, not the system Python.
- **WSL**: VS Code does not auto-activate `.venv-wsl` from that single
  setting. Select it manually: Command Palette → "Python: Select
  Interpreter" → `.venv-wsl/bin/python`, or source it with
  `source .venv-wsl/bin/activate`. A local override file
  `.vscode/settings.local.json` (gitignored) can carry the WSL interpreter
  path; `.vscode/settings.local.json.example` shows the shape.
- Bare `pytest` now works after activation (the launchers were regenerated
  after the venv rename), but still prefer `.venv-win/Scripts/python.exe -m
  pytest` for reproducibility — a bare `pytest` resolves to whatever is
  first on `PATH` if the venv is not active.

## Project Rules (Do NOT break these)

1. **The OOP lane is frozen.** `python/object_oriented_programming/` —
   specifically `decorator.py`, `generator.py`, `multitasking.py`, `dice.py` —
   must not be moved, renamed, or have imports rewritten. (`classes.py` had a
   misspelled sibling import (`orienteded`) that was corrected, not rewritten.)
2. **No comments in code unless explicitly asked.** Coursework scripts are
   heavily commented; do NOT strip existing comments, but do not add new ones
   unless the user requests them.
3. **`transactions.py` filename bug is intentional.** It saves
   `transactionv1.xlsx` to the *current working directory* via a relative
   `wb.save(...)`. Do not "fix" it. Tests encode this CWD-relative behaviour
   with `monkeypatch.chdir(tmp_path)`.
4. **`qrcode_generator.py` saves PNGs relative to the CWD** (uses
   `os.getcwd()`), so tests can point it at `tmp_path`. Do not hardcode the
   script's own directory. Both of these outputs are `.gitignore`d at the
   repo root — running either script from the root, or the
   `execution_time.py` benchmark (which launches all files with the root as
   CWD), drops the artefact there. `tests/test_scripts/test_repo_hygiene.py`
   guards that, so a contributor cannot reintroduce the hazard.
5. **Keep the OOP lane frozen and the imperative lane clean** — files added to
   `python/imperative_programming/` should match their folder's theme exactly
   (`syntax_exercises`, `unit_and_format_converters`, `interactive_games`,
   `math_and_science_calculators`, `fundamental_topics`).
6. **Do not touch `.env`** — it holds local credentials, is gitignored, and is
   never committed.
7. **Keep README tree + `TREE_SKIP` in sync** when folders are added/removed.
   `TREE_SKIP` in `scripts/execution_time.py` excludes generated/vendored paths
   (`.git`, `.venv-win`, `.venv-wsl`, `.pytest_cache`, `__pycache__`, `.coverage`,
  `htmlcov`).
8. **Any file type may be staged and committed — `python/` included.**
   Agents follow the Conventional Commit table below for every commit,
   scoped to the file when that reads better, e.g.
   `fix(login_status.py): catch the empty-answer IndexError`. The previous
   ring-fence on `python/` is lifted: those scripts are the owner's
   portfolio and practice material, **not** the assessed coursework, which
   moved to the private coursework repository on 2 December 2026 (the marked
   CS1IP scripts live there under
   `university_courseworks/year1/semester1/cs1ip/coursework1/`). Two
   consequences still apply: never commit `.env` (rule 6), and never
   rewrite a script's *behaviour* just to tidy it, because documented
   defects are pinned by tests on purpose (rule 11).
9. **Entry points are content-named, not `def main()`.** The lane-wide sweep
   replaced `def main()` with descriptive names (`launch_mp3_player`,
   `summarise_grades`, `generate_qrcode`, ...); only
   `imperative_programming/fundamental_topics/main.py` keeps `def main()` by
   design. Keep new scripts on named entry points, and never regress the
   renamed ones.
10. **Text files are LF, enforced by `.gitattributes`** (`* text=auto eol=lf`,
    with `.joblib` / `.xlsx` / `.pdf` marked binary). Do not reintroduce CRLF
    or mixed endings when editing or creating files.
11. **Documented source defects stay defective — unless the defect is a
    crash or a false result, which get fixed.** Coursework scripts under
    `python/` are not repaired for tidiness. Where a script's misbehaviour
    is the *point* of the exercise, a test pins it and its docstring names
    the defect, so the problem stays visible instead of being quietly
    deleted — the same treatment as rules 3 and 4. Fixing one means editing
    `python/` *and* rewriting the test that documents it, which erases the
    record; that is the owner's call, not a cleanup. Still on the list,
    with the test that pins each: the always-truthy
    `isdigit() != "r" or "p" or "s"` in `rock_paper_scissors.py`'s
    `play_round()`, the two predicates in `login_status.py`'s
    `check_access_status()` (truthiness used where a comparison to `"T"` is
    needed, so "Stop Lying" is unreachable and the `elif` ignores
    `is_new`), and `area_of_circle.py` (no `__main__` guard). `modules.py` is
    deliberately
    **not** on this list — the `e` shadowing is the "Module Conflict Example"
    the file exists to demonstrate. Two defects have been repaired rather
    than pinned, because both made the program lie or crash: the `:.2f` on
    an error string in `arithmetic_expressions.py`'s `format_result()`,
    which killed the results loop and reported bad input for valid numbers,
    and the uncaught `IndexError` on an empty answer in `login_status.py`.
      A third defect was repaired after the audit:
      `fundamental_topics/numbers.py`'s `decimal` circular import,
      which killed the file ~60 lines in whenever run directly
      (the test harness hid it because the real stdlib `numbers`
      is already cached under pytest). Fixed by dropping the file's
      own folder from `sys.path` at the top; direct run now exits
      0, benchmark row FAIL -> PASS, suite unchanged at 1350.
      A fourth was repaired on 30 Sep 2026, this time by the owner rather
      than an assistant: `fundamental_topics/main.py` had carried a
      deliberate `IndentationError` since June — `def main():` with only a
      comment as its body, which is not a statement — and A.I.M added `pass`.
      It is now a working `__main__` guard example, it is measured by coverage
      like every other file, and the two tests that asserted it raised
      `SyntaxError` were rewritten to assert the opposite. Worth recording
      because it is the first repair on this list made by the owner, and
      because it showed the cost: one line of code moved a measured
      denominator, a coverage count, the benchmark FAIL count, the
      lowest-ranked file, the sheet's mean, and two figures in three documents.
      The guards caught every one, which is the first time they have all fired
      on a single change.
    Full detail in
    `NOTES.md`.
12. **Every commit message carries a scope naming the file or folder it
    touched.** `fix(generator.py): resolve import error`, not
    `fix: resolve import error`. The Conventional Commits type still leads so
    linters and Semantic Release keep working; the parenthesised scope is what
    makes the history scannable in `git log --oneline`, where the subject is
    all you see. For a multi-file change, scope to the folder
    (`docs(git_repo_progress/2026/): add the holiday weekly tables`) or name
    the principal file. A commit with no scope at all is wrong even when the
    prefix is right - this was violated five times in a row during the 29 Sep
    2026 session and had to be promoted from a "rule of thumb" to a numbered
    rule to stop the drift.
13. **`git_repo_progress/PROGRESSION.md` is a living document and is updated every session.**
    The review is not a one-off write-up of the 117-day run that closed on
    29 September 2026; it is the running
    record of where the project has got to, and it is updated whenever the
    project moves. On any session that changes the project - new modules, new
    tests, a fixed bug, a new rule, a changed stage of learning - append a row
    to the session log in that file and refresh any figure it quotes. A session
    that ends with the document describing a state the repo has moved past is
    a failed session, even if every test passes. The figures are test-guarded by
    `tests/test_scripts/test_repo_doc_numbers.py`, so a stale number fails the
    suite; the log itself is the part only the agent can maintain, and a rule
     cannot enforce intent. Keep additions append-only where possible so the
     narrative still reads as a progression rather than a rewrite.
14. **Read the context before acting, and ask when the fit is suboptimal. This
     holds in both Plan and Build mode.** Before starting any task, the model
     reads the relevant context - the target file(s), the applicable rule, and the
     `Verify:` command - to confirm it is the right model for *this* task. In
     Plan mode that context is read before a plan is written; in Build mode it is
     read before an edit is made. If the model can do the task but not optimally
     (wrong level, wrong window, logged route), it says so and asks A.I.M whether
     to proceed, rather than forcing a mediocre plan or patch. This applies at
     every capability level; a 1M model is not automatically the right model, and
     a 200K model is not automatically the wrong one. The full task-to-model
     mapping, with effort levels and citations, lives in
     `agentic_models/TASK_MODEL_GUIDE.md`.
15. **A `.gitignore` entry only protects an untracked file.** Git applies
    ignore rules only to files it is not already tracking, so a tracked file
    that matches `.gitignore` stays in the index and a commit still carries
    it. An ignore entry is not a rule until the file is untracked too
    (`git rm --cached <path>`). This is what the `aim.py` incident proved on
    30 September 2026 (`728e155`): the practice file was tracked, so its
    ignore entry did nothing until it was untracked. The only exceptions are
    the seven tracked files named in `tests/test_scripts/test_repo_hygiene.py`:
    the five `syntax_exercises` `.txt` fixtures and the two `roadmap/` PDFs,
    each tracked before its ignore rule existed.

## Term-Time Operating Cadence

- Term time (university) = **maintenance mode**. Daily loop when the owner
  passes through: Python recheck, README/`.md` upkeep and checks, Friday
  career sprint. Heavy learning and new roadmap phases run in holidays only.
- **The owner's real contact hours govern scheduling** (confirmed Mon 28 Sep
  2026): Monday 11:00 AM - 4:00 PM (home 6:00 PM), Tuesday 2:00 PM - 6:00 PM
  (home 8:00 PM, tired), Wednesday **free**, Thursday 9:00 AM - 4:00 PM (home
  6:00 PM), Friday **free**. So Wednesday is the single deep-work day
  (~6 hrs in two blocks: 9 AM - noon, 2 PM - 5 PM), Monday and Thursday are
  2-hour late-evening maintenance slots (7 PM - 9 PM), Friday holds the career
  sprint plus a review block (2 PM - 4 PM and 7 PM - 9 PM), Tuesday takes a
  **morning block (8:30 AM - 10:30 AM)** before its late finish with the
  evening left as rest, and Saturday/Sunday are
  a fixed **7:00 PM - 9:00 PM** review slot that is the same in semester and
  holidays - only holiday weekdays expand (to the 9:00 AM - 9:00 PM Times Off
  window). Per-day tables live in `NOTES.md` and both `YEAR2_SEMESTER*.md`
  files in the private coursework repository; those are the authority, not
  this summary.
- Each pass-through is logged as a dated row in `NOTES.md`'s maintenance log,
  using the week frame of the private repository's
  `university_courseworks/year2/` tree; the row states the previous week(s)
  covered as of the logged day. The log records what was
  done, not a quota - a Tuesday logged with only its morning block is a
  legitimate partial, and a rest evening is not a missed session.
- `postgresql/` will gain **experimental folders during term**; they are
  learning scratch, full-pace work happens in Summer 2027 Block II. Never
  force experimental files into a commit.

## Commit Conventions (Conventional Commits)

Full reference (task-to-keyword table, scopes, breaking-change markers, footer
phrases): `agentic_models/COMMIT_KEYWORDS.md`.

Standard prefixes give automated tools (release pipelines, linters, changelogs)
structured history and keep the log scannable:

| Prefix | Usage | Example |
| --- | --- | --- |
| `feat` | New feature / new source file / new script | `feat(generator.py): add QR-code entry point` |
| `fix` | Patches a bug or resolves a runtime error | `fix(clock.py): resolve timing drift` |
| `docs` | Documentation only (README, docstrings, notes) | `docs(README.md): update setup commands` |
| `refactor` | Restructure/move code without changing behaviour | `refactor(alarm_clock.py): move to syntax_exercises` |
| `test` | Add or modify automated tests (pytest) | `test(test_ranking_docs.py): guard heading drift` |
| `style` | Formatting only — no logic changes | `style(imports): sort imports` |
| `chore` | Maintenance, housekeeping, `.gitignore` | `chore(.gitignore): ignore .env` |
| `ci` | CI / pipeline workflow changes | `ci(workflow): add pytest run` |
| `perf` | Performance improvement | `perf(search.py): cache lookups` |
| `build` | Build system / dependencies | `build(requirements.txt): pin coverage` |
| `revert` | Undo a previous commit | `revert(clock.py): undo the timing-drift fix` |

### Rules of thumb

- **Creating a file** → primary `feat`; use `test` for a new test file, `docs`
  for documentation, `chore` for config like `.gitignore`.
  - `git add <file_path>` then `git commit -m "feat: create <file_name>"`
- **Running a file** → Git tracks changes, not local execution. Execution gets
  committed under `ci` (automated workflows) or `chore`.
- **Moving / relocating a file** → `refactor`.
  - `git mv <old_path> <new_path>` then
    `git commit -m "refactor: relocate <file_name>"`
- **Every commit message carries a scope naming the file or folder it
  touched** - this is mandatory, not a style preference. The Conventional
  Commits prefix still leads, with the name in parentheses straight after:
  `fix(generator.py): resolve import error`,
  `refactor(alarm_clock.py): move to syntax_exercises`,
  `test(test_ranking_docs.py): guard heading drift`,
  `docs(FILE_SCORES.md): align headings with table finals`. For a change
  spanning many files, scope to the folder or area instead
  (`docs(git_repo_progress/2026/): add the holiday weekly tables`) or, if
  that still reads badly, name the principal file. A commit with no scope at
  all is wrong even when the prefix is right. This keeps the type
  machine-readable for linters and Semantic Release while keeping the subject
  human-readable. **Merge commits are exempt**: the forge generates their
  subject from its own template, so no amount of discipline puts a scope on
  one, and since branch-and-PR is now the default correction path every
  correction would otherwise add a violation. The guard skips them by parent
  count rather than by matching the word "Merge", so a squash or rebase merge
  is covered too.
- **Sequence the work easiest-and-safest first, hardest-and-riskiest last.**
  Order steps so difficulty and risk rise together - a docstring, a guard
  test, a mechanical rename, a frozen-lane change, a history rewrite - rather
  than doing the delicate thing first and building on an unverified baseline.
  Each step leaves the suite green, so when the risky step runs there is
  already a known-good state to fall back to. State the ordering up front
  before touching anything, and re-verify between steps rather than batching.
  The point is that a mistake made at step 1 is caught by a cheap test, while
  the same mistake at step 5 is caught by a reviewer.
- **Avoid non-standard prefixes** like `file(...)`. They work for solo repos
  but break commit linters (`commitlint`), changelog generators, and Semantic
  Release, which only understand the standard types.

## Git Workflow — Status Message Meanings

| Command | Output | Meaning |
| --- | --- | --- |
| `git status` | `On branch main / up to date with 'origin/main'` | Working tree clean; local matches remote |
| `git status` | `Changes not staged for commit:` | Files modified locally, not yet `git add`ed |
| `git status` | `Untracked files:` | New files not yet tracked by Git |
| `git add .` | *(silent)* | Staged all changes for the next commit |
| `git commit -m "msg"` | `[main 1a2b3c4] feat: add module` | New snapshot created locally |
| `git push origin main` | `To github.com:... main -> main` | Local commit history uploaded to remote |
| `git push` | `[rejected] (fetch first)` | Remote has commits you lack; run `git pull` first |
| `git pull` | `Already up to date.` | Local is synced with remote |
| `git pull` | `Updating 1a2b3c4..5d6e7f8` | Fetched and merged remote changes |
| `git merge <branch>` | `CONFLICT (content): file.py` | Overlapping changes; resolve manually |

### Remote / mirror workflow

- There are **three remote namespaces**. `origin` and `github` each carry the
  two **Project** push URLs (GitHub Project, GitLab Project) and nothing else;
  `backup` carries the two **Backup** push URLs (GitHub Backup, GitLab Backup)
  and nothing else. Every URL is SSH, so one keypair authenticates all six and
  no token lives in the repository.
- Push to `origin`, and the two Projects update:
  `git push origin main`
- The Backups do **not** move with that push. They advance on their own weekly
  cycle, run by `scripts/sync_backup.py`, which takes the newest `main` commit
  whose GitHub Actions run and whose GitLab pipeline are *both* green - see
  "Weekly Backup sync" below. The split is what keeps the two synchronisations
  from being able to touch each other: no command that updates a Project can
  reach a Backup, and no command that updates a Backup can reach a Project.
- **Never force-push `main`.** That history is the portfolio's public face and
  every mirror follows it, so rewriting it is the one destructive git action
  left here. Since 4 October 2026 this is **enforced server-side**, not merely
  stated, on the two public mirrors - see the table below.
- **Force-pushing a branch is allowed**, with `git push --force-with-lease`
  rather than `--force` so a stale local ref cannot clobber someone else's
  work. This is the correction path: when a pushed commit is wrong, branch
  from `main`, amend or re-commit there, force-push the branch, and open a
  pull request rather than editing `main` in place. `--force-with-lease`
  refuses when the remote has moved since the last fetch, which is exactly the
  case a blind `--force` would destroy. Branch protection targets `main` only,
  so this path is unaffected by any of the settings below.
- This holds on **all four mirrors**, backups included. A branch that is
  rewritten on the GitHub Project but not on the GitLab Backup is a half-fixed
  correction, so all four have to end up at the same commit. That is a rule
  about *content*, and it is enforced by checking that the two Projects are
  level and that each Backup still sits on the Project's history, rather than
  by locking them all - see the subsection below, because the backups are
  deliberately left unlocked.

#### Weekly Backup sync (added 4 December 2026)

The two Backup mirrors are moved by `scripts/sync_backup.py`, not by an
ordinary push. Five rules, each of them asserted rather than merely stated:

- **Weekly, and the date is the schedule.** The gate is the committer date of
  the Backup tip itself: younger than seven days means the week is not up,
  seven days or older means the sync is due. There is no state file to store
  and no run history to lose, so a clone that has never run the script still
  computes the right answer, and a missed run leaves the next one late rather
  than quietly dropping a week.
- **Only a successful build moves it.** The script scans the newest commits of
  `main` and takes the first whose GitHub Actions run *and* whose GitLab
  pipeline both report success. Green on one CI only is not enough, and neither
  is a commit re-run to red after an early green: the newest completed run is
  what counts. A run still queued or in progress is not a success either, so
  every run for the commit has to be finished before the newest conclusion is
  read - "green" never means "green so far". A run left in flight therefore
  holds the backup back rather than letting it move, which is the safe
  direction: the mirror window beside this turns a run that never finishes
  into a red suite, instead of a red build quietly becoming a recovery copy.
- **What it pushed is read back before the run reports success.** A push
  returns one command's word for two mirrors, so each push URL is asked for
  its `main` afterwards and must name the commit that was pushed, and the
  commit's whole object graph is resolved before the success line is printed.
  A mirror that did not move, or a snapshot whose objects do not all resolve,
  is exit 1 rather than a green line in a cron log.
- **The two synchronisations cannot tamper with each other.** They are
  separated by remote configuration rather than by care. `origin` and `github`
  cannot push a Backup, `backup` cannot push a Project, and every URL is SSH,
  so each side authenticates the other by key instead of by a credential
  helper that both routes would share. `TestSyncBackupPolicy` asserts the
  split - including that `backup` names *both* Backup mirrors as push
  destinations, since it once carried a single push URL while its fetch URL
  named GitHub and the weekly push therefore reached one mirror only - so a
  regression in it fails the suite rather than surfacing as a surprise push.
- **It never forces.** When the Backup tip is not an ancestor of the
  candidate, the script stops and says so: a diverged backup is the owner's
  decision, not something to resolve with `--force`.

Because the script only binds the mirrors when it runs, and the Backup has
been moved by hand between weekly runs, `TestBackupHoldsOnlyCompleteGreenBuilds`
holds the tip itself to the same two claims - green on both CIs through the
script's own checkers, and complete on disk - so a hand push of a red or
truncated commit fails the suite instead of passing every level and ancestry
check there is.

Exit codes: `0` for everything that needs no person (not due, already current,
no green commit in the scan window, or a successful push) and `1` for the cases
that do (an unreadable remote or a refused push). `--dry-run` reports the
candidate commit without pushing it.

An OpenCode automation (`aut_241f09c34001bC55T8tsJ6OHZk`) runs it every Monday
at 09:00 Europe/London; running it by hand is the fallback when the machine was
off. The companion guard allows `LATE_DAYS = 10` against the script's
`WINDOW_DAYS = 7`, so one missed week reads as a printed note and two as a red
suite.

#### Shared files with University-Courseworks (added 4 December 2026)

`scripts/propagate_shared_files.py` keeps the coursework repository's copies of
the eight shared files in step with this repository: the six requirement
manifests, `scripts/test_report.py` and `.gitattributes`. It runs in the same
weekly automation, immediately after the Backup sync, and only when this
repository's tip is green on **both** CIs - a red or still-running tip copies
nothing, which is what "assuming successful" means here. The bytes come from
that same tip rather than from the working tree: a shared file edited but not
committed is content no CI has seen, so the copy reads `git show` and an
uncommitted edit here moves nothing over there.

Four files are deliberately not in that list, and the script names them rather
than leaving them out silently: `restore_clone_content.py` restores the
coursework tree over there and only this repository's empty directories here;
`.github/workflows/tests.yml` and `.gitlab-ci.yml` install pytest alone on the
coursework side instead of this repository's full pin set, which nothing over
there imports; and `requirements/DEPENDENCIES.md` is documentation rather than
a manifest. The coursework suite runs against the copied files before anything
is committed, and a failure puts the files back instead of committing them.
The script also refuses to push anywhere that looks like a public remote, so
the privacy rule is enforced by the tool rather than by remembering it.

#### CI watcher (added 5 December 2026)

Watching two CI dashboards after a push is the last manual step left in this
workflow, so an OpenCode automation does it instead. The `ci-watcher: both
CIs for the Project tip` automation (`aut_2523f1221001wolsDFTuWBMh0I`) runs
every ten minutes and reads the GitHub Actions runs and the GitLab pipelines
for the `origin/main` tip with plain HTTP calls: no model runs, no tokens and
no shell, so a check costs nothing and stays silent while nothing changes.

It reports into this session only on a transition - a tip that turns red, a
tip that turns green on both CIs, the first check after it is created, a
workflow that has produced no completed run after three hours, or a CI API
that cannot be read for two hours. Its policy matches `sync_backup.py` -
newest completed run, both CIs required - with one addition: a tip whose
runs are still going reads as pending rather than inheriting whatever its
earliest run said, because the question the watcher answers is "may I stop
watching this push?".

Each tip's status is announced at most once. A check that cannot read an API
and recovers on the next one has not seen anything change, so it stays
silent: the same green line reached this session three times for `93ef7d6`
on 7 December 2026 - one real report and two recoveries from a single failed
read - which is the behaviour this rule replaced. Pausing the automation to
rewrite it named the cause, `tip read failed: getaddrinfo ENOTFOUND
api.github.com` - a DNS blip, not the 60-an-hour unauthenticated GitHub
budget this watcher shares with the branch-protection guard. The reason for
the most recent failed read is now kept in the automation's state for an
hour after it happens, so a repeated blip can be read out of
`automation.list` with nothing sent, and a report that does follow a failed
check names that reason inline; the two stuck-state alerts are unchanged and
carry theirs as before. Automations have no update operation, so a behaviour
change means deleting and recreating one - which is why the id above differs
from `aut_246f456f7001qS08MnaeqYsjmf` in the 4 December session row, and why
the run count starts at zero.

The watcher is advisory and the script remains the gate. It never pushes
anything, and `sync_backup.py` still re-reads both CIs itself before a
Backup moves, so a blind or wrong watcher can cost a notification but never
a mirror. A red message says that the Backups will skip the tip, which is
the same fact the sync will act on later in the week.

#### Server-side protection on `main` (added 4 October 2026)

The rule above is now backed by repository settings rather than discipline -
but **only on the two Project repositories, and the backups are left open on
purpose**. GitHub expresses this as a **ruleset** and GitLab as a **protected
branch**, so the wording differs; the effect is what matters.

| Repository | Protection | State on 4 Oct 2026 |
| --- | --- | --- |
| GitHub Project | ruleset `main-protection` | Active - bypass list empty, rules `deletion` + `non_fast_forward`, targets the default branch |
| GitLab Project | protected branch `main` | Protected - `allow_force_push: false`, *Allowed to push: Maintainers* |
| GitHub Backup | **none, deliberately** | Unprotected - see below |
| GitLab Backup | **none, deliberately** | Unprotected - see below |

**Why the Projects are Maintainers-only on GitLab.** GitLab's project roles run
Guest (10), Reporter (20), **Developer (30)**, **Maintainer (40)**, Owner (50).
Developer is the lowest role that can write code: it can clone, push to
branches, open merge requests and run CI, but not change settings, manage
members, or merge into a protected branch. The ladder therefore already splits
the work - Developers *produce* a change on a branch, Maintainers decide what
lands in the shared history - and the protection is only worth anything while
that split survives. *Allowed to push: Maintainers* keeps it: a Developer can
open a merge request against `main` but cannot land it, so one reviewed step
stays the only path onto the public face. "*Allowed to push: Developers +
Maintainers*" would let a Developer write straight to `main`, which protects it
from Guests and Reporters and from nobody who actually works on the repository.

Nothing changes for A.I.M today, since he is the sole owner and holds no other
role; the setting is behaviourally identical to its former level-30 value while
he works alone. It is set this way so the *intent* is held by the permission
system rather than by vigilance - adding a collaborator as a Developer later
then cannot silently hand them direct write access to `main`. This mirrors
GitHub, where the empty bypass list denies that route to every role including
the owner, and it matches the rule of thumb this repo already follows: adding a
collaborator needs no permission, but the rules should make an unreviewed push
to `main` impossible rather than merely discouraged.

**Why the asymmetry is the design and not a gap.** A backup exists to be
restorable. If the backups carried the same two rules, then the one moment
they are needed - `main` has been damaged and history has to be restored -
would be the moment both the Project rules and the backup rules refuse the
write. Protecting a backup removes the only property that makes it a backup.
The Projects are the public face, so that is where a random or accidental
force-push does the damage worth preventing; the backups are the recovery
target, so that is where free writing is the feature.

The cost is honest and worth naming: with the backups unlocked, a force-push
reaches them and is refused by the Projects, so the backups **can** drift from
the Projects. That is why the invariant is not enforced by locking everything.
`TestMainBranchProtectionIsEnforced` checks the two Projects' settings over the
unauthenticated API, and `TestMirrorsAreLevel` checks the rest over SSH: the
two Projects resolve `main` to the same commit as the local HEAD, the two
Backups agree with each other, each Backup tip is an ancestor of `main`, and
the tip is inside the weekly window. Because the weekly import carries the
file itself, the class runs on both sides of the split: in a Backup clone
local HEAD *is* the Backup tip, so the same assertions are made with the
roles swapped rather than dropped. The first says the public face is locked;
the second is what actually keeps the mirrors consistent now that the backups
are not.

**Escape hatch.** When a rewrite of `main` is genuinely necessary: set the
GitHub ruleset `main-protection` to `Disabled`, tick "Allowed to force push" on
the GitLab protected branch, perform the rewrite on the two Projects
(`git push origin main`), move the Backups onto the new history
(`git push backup main`), then restore both settings. The backups need no
unlocking, so this is already a partial-restoration risk rather than a
four-way one. The settings change is deliberate and leaves an audit-trail
entry, which is the point.

One thing that **cannot** verify any of this: `git push --dry-run`. Protection
is enforced in the server's `receive-pack` hook, and `--dry-run` is documented
as "do everything except actually send the updates", so the hook is never
reached and a dry-run reports success on a protected and an unprotected branch
alike. Reading the settings, or making a real push, is the only way to know.

- **Additions do not need per-instance approval.** New source files, new tests,
  new documentation sections, new folders, and new remotes or branches may be
  added and committed under the Conventional Commit table above without asking
  first. The two standing limits are unchanged: never commit `.env` (rule 6),
  and never repair a documented defect just to tidy it (rule 11). Everything
  else that would once have prompted a question — "may I add this file?", "may
  I create this branch?" — is pre-approved.

### Correcting something already pushed

**A mistake on `main` is corrected on a branch, never on `main` directly.**
The sequence is: open a branch, commit the fix there with a subject stating
both the change and the issue behind it, verify the fix properly, then
force-push the branch and open a pull request. `main` itself is never
force-pushed, so a bad commit is not erased - it is superseded.

The owner's wording, which is the rule: *"if a mistake is made on main, please
make a pull request, review it, investigate, check, and after creating a
branch to fix, stating the git commit fix and the issue behind it, force push
it in when all parts have been fixed - i.e. met the satisfied functions with
little to no bugs, especially when running and executing user inputs."*

That last clause is the part that matters most: the branch is not ready on
"the tests pass" alone. Before force-pushing, the fix has to be shown working
under the way a user actually meets the code:

- the **full suite green**, run more than once, not once;
- for a change to a script, the script **executed for real** with representative
  user input, not merely imported - `scripts/execution_time.py --all` when
  anything under `python/` changed, since that is the only harness that runs
  every file standalone;
- for a change to the CWD-relative writers (`transactions.py`,
  `qrcode_generator.py`), run them and confirm the artefact lands where the
  rule intends and that no stray file reaches the repo root;
- the behaviour that was wrong **reproduced before the fix** and shown absent
  after it, so the fix is demonstrated rather than asserted;
- any test added to prove it is confirmed to **fail against the old code**,
  otherwise it may be passing for an unrelated reason.

**When a follow-up commit is still the right answer.** A branch and a pull
request cost a review and a merge; that is worth it when the wrong content
must be *replaced* rather than merely countered. A one-line doc fix, a typo in
a comment, or a correction that a reader benefits from seeing in the log is
better served by an honest follow-up commit on `main` - the history then shows
the mistake *and* the correction, which is worth more to a reader than a tidy
log. The deciding question is whether the wrong state was ever useful to
anyone: if it was, keep it visible and correct it forward; if it was pure
noise, supersede it on a branch.

**Force-pushing the branch is expected** once the fix is verified, and
`--force-with-lease` is used rather than `--force` so a stale local ref cannot
clobber someone else's work. The same applies on all four mirrors: a branch
rewritten on the GitHub Project must get the same shape on the GitLab Backup,
or the correction is half-applied.

## Feature Summary (what exists today)

- 92 imperative scripts, 21 functional, 41 OOP, plus `advanced_projects`
  (machine_learning notebooks, transactions xlsx pipeline, music player).
- `scripts/test_equity.py` measures test-equity across the portfolio: a composite surface (methods, attributes, command types, input/output points) versus pytest cases plus guard assertions, attributed per module via resolved FILE/FOLDER constants. `tests/test_scripts/test_test_equity.py` guards it: 160 modules, 159 with tests, 1 full-range failure (the deliberate `main.py` stub), density CV 2.72 ratcheted at 2.72 (measured baseline 2.7132), min/max ratio 450 ratcheted at 450 (measured 432.67).
- 1634 passing tests, ~99% line coverage and 95% branch coverage (149 of the
  160 measured `python/` files at 100% lines, including both music-player
  GUIs; the 160 non-`__init__.py` files are the number a docstring sweep
  covers). The 160 counts files that carry at least one statement. The
  coverage table prints 182 rows because it also lists 22 files that have no
  statement - the empty `__init__.py` files - which report 100% without
  anything having run. `main.py` was until 30 Sep 2026 a deliberate
  `IndentationError` stub, excluded from the report because it could not be
  parsed; A.I.M added `pass` so it runs, and it is measured like every other
  file now. Branch coverage is
  enabled in `[tool.coverage.run]` because line coverage alone read 99%
  while 99 branch directions had never executed - `sine_rule.py` was at
  100% lines with 21 of its 92 branches unexercised. A 2026 audit closed
  49 of those arcs (38 tests); **53 remain open across 28 files**. An earlier
  draft split those into "10 in caps, 18 import guards, 22 assorted", but that
  arithmetic was never verifiable: coverage only names 16 of the 53 arcs (the
  other 37 carry no line numbers in the report), so any precise per-category
  split is a guess. What is solid: 21 of them are in the four documented
  dead-by-design caps (`conditions.py` 12, `dictionaries.py` 4,
  `variables.py` 3, `generator.py` 2), the largest single contributor being
  `conditions.py`, whose hardcoded `temperature = 25` makes most of its
  branches unreachable. The rest are spread thin, one or two per file. The two
  newest functional teaching files are `functools_module.py` (cache,
  lru_cache, partial, reduce, singledispatch, wraps) and
  `statistics_module.py` (12 core measures) - the latter sits in the
  functional lane because `imperative_programming/fundamental_topics/
  numbers.py` shadows the stdlib `numbers` module that `statistics`
  imports internally, so a copy placed there dies on
  `AttributeError: module 'numbers' has no attribute 'Number'`. That
  placement still stands even though `numbers.py` itself now runs clean
  standalone, because the shadowing - not the crash - is the problem.
  `itertools_module.py` now demonstrates all 20 public names, and
  `numbers.py` / `dictionaries.py` gained a `bytes.hex` block and a
  `setdefault` block respectively. Full suite
  now runs in ~21s with 0 warnings (`TestModules` stubs
  `pkgutil.walk_packages`, so the `help("modules")` line in `modules.py`
  no longer scans every installed package - that scan cost ~20s and
  dragged in 12 third-party deprecation warnings). `conftest.py`
  per area
  provides `run_script()` which
  runs scripts via `runpy` with mocked `input()` / `time.sleep()` and
  optional `cwd` for file-writing tests.
- Coverage caps by design (do NOT "fix" the scripts to chase lines): the
  remaining 38 uncovered lines sit only in the eleven capped scripts -
  `variables.py` (8), `conditions.py` (6), `classes.py` (6),
  `generator.py` (5), `dictionaries.py` (4), `abstract_classes.py` (2),
  `device.py` (2), `drink_script_example.py` (2), and one each in
  `login_status.py`, `polymorphism.py` and `rock_paper_scissors.py`. The 8
  lines in `classes.py` and `drink_script_example.py` are the
  `except ImportError:` fallback bodies and the `sys.path` block added when
  those two files were made runnable outside pytest; they cannot execute under
  a test run, because `pythonpath = ["python"]` satisfies the first import
  before the fallback is ever reached. That is the deliberate price of two
  files that run at all - see the runnability audit in `NOTES.md`.
  `variables.py` (75%) has hardcoded booleans whose nested
  "Stop Lying"/"Accident or Intended?"/offline branches are unreachable
  without editing source; OOP `generator.py` (90%) has a dead
  `elif execution_time >= 3600` branch that can never fire after the
  earlier `>= 60` elif. Additional
  dead-by-design caps documented during the full-path sweep:
  `conditions.py` (92%) hardcodes `temperature = 25` / `name = "A.I.M"` so the
  hot/bit-cold/cold branches and the name-while-loop body can never run;
  `dictionaries.py` (88%) calls `capitals.clear()` before its keys()/values()/
  items() loops so those loop bodies are unreachable; `abstract_classes.py`
  (92%), `device.py` (96%) and `polymorphism.py` (97%) keep `pass` bodies
  inside abstract methods that can never be invoked; `login_status.py` (93%)
  compares a bound method to a string (`is_admin[0].upper == "T"`), which is
  never True.
- `scripts/execution_time.py`: interactive `tree /f`-style project map +
  per-folder benchmark report over five statuses - `PASS` (ran and exited
    cleanly), `INTERACTIVE` (stopped at an `input()` prompt, which is what 62 of
    the 183 files the harness walks do), `TIMEOUT` (ran past 2s), `FAIL` (raised
    a real error, currently none — `main.py` was the only one until A.I.M added
    `pass` on 30 Sep 2026, which makes it a `PASS`) and `ERROR` (the harness
    could not launch it, currently none). It benchmarks
  `sys.executable` rather than a bare `python`, so it measures the pinned .venv-wsl
  interpreter, and derives `PROJECT_ROOT` from `__file__` rather than a baked
  absolute path.
- `FILE_RANKING_GUIDE.md` and `FILE_SCORES.md`: a 0-100 scoring guide and the
  results for all 160 non-`__init__` Python files under `python/`. Five
  criteria — Readability, Fixability, Robustness, Risk and Durability —
  weighted differently per tier: a **learning** script is judged on whether a
  reader can learn from it (Readability 35%), an **applied** project on whether
  a user can rely on it (Fixability and Robustness 30% each). The split is
  measured, not assumed: a file is Applied if it imports a third-party library,
  hardcodes a path, or exposes a class interface, which assigns 8 files to
  Applied and 152 to Learning. **Risk** is a separate criterion because "is it
  broken" and "what happens if it is" are different questions — a script that
  prints a wrong answer is worse than one that crashes. Every score is
  generated from measured signals by `scripts/measure_ranking_signals.py` and
  `scripts/score_ranking.py`, so a disputed score is a disputed formula rather
  than a disputed memory. Each entry carries a criterion-by-criterion
  breakdown and a written reason.
  Overall average: 84.6/100 (band B — Strong). Only 2 files score below
  70; the weakest are `strings.py` (64) and `variables.py` (69), both flat
  scripts with no function boundary — `strings.py` runs 321 lines, so a reader
  must hold the whole file at once and a test can only exercise it end to end.
  See `FILE_SCORES.md` for the full breakdown.
- Postgres is planned (`psycopg2` installed, `postgresql/sandbox/aim.sql`
  reserved) but not started.

## References

`git_repo_progress/PROGRESSION.md` is the narrative review of the run from 4 June to 29
September 2026, and of every session since:
the stages of learning and what evidences each, the corrections and mistakes
made by both A.I.M and the assistants, and how the AI collaboration was
arranged - including the point where Claude and Gemini were replaced by
OpenCode for terminal work, and the fourteen-model free rotation. Its numeric
claims are test-guarded by `tests/test_scripts/test_repo_doc_numbers.py`, so a
stale figure there fails the suite like any other.

External study/project resources tracked in `NOTES.md`. The local module
briefing documents, and the rolling three-year reference
`university_modules/UNIVERSITY_MODULES.md` (2025/26-2027/28: academic dates,
module semester splits, briefing instructions/objectives and the official
University of Reading module-catalogue links for every module), moved with
the assessed coursework to the private coursework repository on 2 December
2026.

### Codedex Projects

| Resource | Purpose | URL |
| --- | --- | --- |
| 50 Terminal Project Ideas | Beginner CLI Python project list | <https://www.codedex.io/projects/50-terminal-project-ideas-using-python> |
| Roman Numeral Converter | Data-format conversion exercise | <https://www.codedex.io/projects/convert-roman-numerals-with-python> |
| Word Guessing Game | Game-loop state machine exercise | <https://www.codedex.io/projects/build-a-word-guessing-game-with-python> |
| Create a GIF | Pillow image generation | <https://www.codedex.io/projects/create-a-gif-with-python> |
| Generate a QR Code | qrcode image output | <https://www.codedex.io/projects/generate-a-qr-code-with-python> |
| Build Pong with PyGame | Real-time physics / collision engine | <https://www.codedex.io/projects/build-pong-with-pygame> |
| Web Scrape Amazon with Beautiful Soup | DOM parsing / HTTP extraction | <https://www.codedex.io/projects/web-scrape-amazon-with-beautiful-soup> |
| Build a Discord Bot | Async network event loops | <https://www.codedex.io/projects/build-a-discord-bot-with-python> |
| Automated Scheduling Alert System via SMTP | Email automation / background tasks | <https://www.codedex.io/projects/automate-secret-santa-emails-with-smtp> |
| Analyze Spreadsheet Data with Pandas & ChatGPT | DataFrames + LLM-driven EDA | <https://www.codedex.io/projects/analyze-spreadsheet-data-with-pandas-chatgpt> |
| Visualize YouTube Data with Plotly | Multi-variable time-series visualisation | <https://www.codedex.io/projects/visualize-youtube-data-with-plotly> |
| PostgreSQL Data Analysis | Relational database aggregates / `.groupby()` | <https://www.codedex.io/projects/analyze-twitch-data-with-sqlite> |
| Analyze Custom Library Data with SciPy | Scientific statistics / variance models | <https://www.codedex.io/projects/analyze-us-census-data-with-scipy> |
| Analyze Premier League / Baseball Stats (Pandas + Matplotlib) | Time-series wrangling / moving averages | <https://www.codedex.io/projects/analyze-baseball-stats-with-pandas-and-matplotlib> |
| Predict Home Prices with Linear Regression | Supervised predictive modelling | <https://www.codedex.io/projects/predict-home-prices-with-python-and-linear-regression> |
| Image Object Detection with Hugging Face | Computer vision / pre-trained transformers | <https://www.codedex.io/projects/detect-hotdog-with-hugging-face> |
| Custom Search Engine with Exa AI | Dense vector semantics / neural indexes | <https://www.codedex.io/projects/build-a-custom-search-engine-with-exa-ai> |
| Voice Virtual Assistant with ElevenLabs | Multimodal audio streaming | <https://www.codedex.io/projects/create-a-voice-virtual-assistant-with-elevenlabs> |

### Roadmaps & Learning Platforms

| Resource | Purpose | URL |
| --- | --- | --- |
| AI & Data Scientist Roadmap | Systems architecture guide | <https://roadmap.sh/ai-data-scientist> |
| Business Case Modelling Tracks | Production analytics portfolios | <https://learn.365datascience.com/projects/> |
| Enterprise GenAI Projects | LLM vector and application implementations | <https://www.projectpro.io/genai-projects> |
| Core Data Science Projects | Scaled production data-science implementations | <https://www.projectpro.io/projects/data-science-projects> |
| Applied ML Algorithms | Supervised/unsupervised ML frameworks | <https://www.projectpro.io/projects/data-science-projects/machine-learning-projects-in-python> |
| Neural Networks Projects | Deep learning production systems | <https://www.projectpro.io/projects/data-science-projects/deep-learning-projects> |

### University Module Briefings (private repository)

The module briefings for all three years, and the assessed coursework itself,
moved to the private coursework repository on 2 December 2026: this public
repository no longer carries them, so no path under `university_courseworks/`
resolves here. The briefings are non-code documents (HTML and text), the
marked scripts are listed in that repository's own README, and the rolling
three-year reference `university_modules/UNIVERSITY_MODULES.md` holds the
academic dates, semester splits and module-catalogue links for every module.

### Assessed Coursework Scripts (marked work — handle with care)

The assessed coursework - the marked CS1IP scripts with their `.java`
counterparts, the sorting fixtures and the module briefings - is held in the
private coursework repository since 2 December 2026, and the risk profile
below still governs it there: behaviour that was correct on submission day
should not be changed casually, and nothing in this repository's `python/`
tree duplicates it (checked - only the filename `volume.py` coincides, as an
unrelated calculator script under `math_and_science_calculators/`). The
private repository carries its own pytest suite as the safety net, and the
relevant briefing should be read before anything in it is edited.

> Dates, semester splits, briefing instructions/objectives and official
> University of Reading module-catalogue links for every module across all
> three years: `university_modules/UNIVERSITY_MODULES.md` in the private
> coursework repository. Official BSc Computer Science (UCAS G400) course
> pages: 2025/26, 2026/27 and 2027/28 entry (the 2025 page redirects to
> 2026/27; the 2027 page is not live yet).
