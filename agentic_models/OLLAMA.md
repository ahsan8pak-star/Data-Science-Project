# OLLAMA.md — the local Ollama tier: models, settings and commands

**Read this before routing a task to a local model.** Companion to
`TASK_MODEL_GUIDE.md` (the demand side), `AGENTS.md` (the OpenCode rotation)
and the Freebuff fallback section of `AGENTS.md` (the cloud tier). This file
is the local tier: how Ollama works, what each installed model can do, and
the exact model, setting and command for each job.

**Retrieved and verified 25 December 2026** against the machine itself:
Ollama 0.40.25 serving on `localhost:11434`, nine models installed, AMD
Radeon iGPU with 13.9 GB shared RAM and no NVIDIA card. Hardware and
inventory facts were read from the machine (`ollama list`, `ollama show`,
PowerShell `Win32_ComputerSystem`), not from a model card; the behaviour and
command facts come from the official documentation at
<https://docs.ollama.com> (index at `/llms.txt`) read the same day.

**Freebuff does not document Ollama.** Checked `freebuff.com/docs/models`
and the docs mirror on 25 December 2026: no mention anywhere. The two tiers
are complementary, not overlapping. Freebuff is the *cloud* fallback, chosen
in the picker under the composer when OpenCode's free quota times out;
Ollama is the *local* provider configured in
`~/.config/opencode/opencode.json`, and on it nothing leaves the machine —
which also makes it the only tier with no data-use question attached.

## Routing discipline: state the model, the setting and the prompt

**Before any task runs on a local model, three things are stated, or the
task is handed to a better row instead.** This is binding, not a
preference — a task that slips through on the default row without them is a
routing failure even when the answer looks right:

1. **The exact model** — the full tag, `qwen3.5:9b`, never "the local
   model" or "the small one".
2. **The exact setting** — the `think` value the request will send
   (`true`, `false` or `null` for the model default) and the context length
   it will run at (64,000 for the OpenCode rows, the model's native ceiling
   where that is lower).
3. **A refined prompt** — in the repository's Goal / Files / Constraints /
   Verify shape, not the raw request. The refinement is where the task is
   made specific enough to be checked.

**If a more appropriate model exists, do not let the task go through on the
current one.** Either switch automatically — local rows are free, offline
and interchangeable, so switching costs nothing but a model load — or state
the better model, its exact setting and the refined prompt for it, so the
task can be re-sent properly instead of merely completed. When the current
model is genuinely wrong for the task (window too small, no vision, no
thinking where the task needs reasoning), the hand-off form from
`AGENTS.md` applies: name the better row first, say what has not been done,
and stop.

## How Ollama works

- **A local server, not a library.** `ollama serve` (on Windows the app
  runs it) listens on `http://localhost:11434`. Models are GGUF files pulled
  from a registry into `~/.ollama/models`, loaded into RAM on first use and
  unloaded again after about five minutes idle (`ollama ps` shows what is
  resident; it was empty on 25 December 2026 with everything cold).
- **Three API surfaces on one port.**
  - Native: `/api/chat`, `/api/generate`, `/api/embed`, `/api/show`,
    `/api/tags`, `/api/ps`.
  - **OpenAI-compatible**: `/v1/chat/completions`, `/v1/embeddings` — this
    is what OpenCode's provider uses (`@ai-sdk/openai-compatible`,
    `baseURL http://localhost:11434/v1`).
  - Anthropic-compatible: `/v1/messages`.
- **No key locally.** The local server authenticates nothing; an API key
  (`OLLAMA_API_KEY`) applies only to Ollama's cloud endpoint at
  `https://ollama.com`. Nothing in this repository needs the cloud side.
- **Context is chosen by the server, not the model card.** Ollama defaults
  the allocated context by VRAM: under 24 GiB it starts at **4k**, which is
  the case on this 13.9 GB machine. OpenCode needs **64k or higher**, so the
  context must be raised explicitly — either the slider in the Ollama app's
  settings, or `OLLAMA_CONTEXT_LENGTH=64000 ollama serve`. This machine had
  **not** been set to 64,000 as of 25 December 2026; until it is, every
  local row runs at the 4k default regardless of what the model supports.
- **Thinking is a per-request field.** `"think": true` requests the
  reasoning trace, `false` suppresses it, `null` takes the model default,
  and a string selects a named level where the model declares one (read the
  exact values from `curl localhost:11434/api/show -d '{"model": ...}'`).
  Models with no thinking metadata simply have no field to send.

## The nine installed models

Sizes are what `ollama list` measured on 25 December 2026; context figures
are each model's native ceiling from `ollama show`, not the allocated 4k.

| Model | Size | Native ctx | Capabilities | Thinking | Role (as labelled in `opencode.json`) |
| --- | --- | --- | --- | --- | --- |
| qwen2.5-coder:3b | 1.9 GB | 32,768 | completion, tools, insert | none | Fast Scratch |
| qwen2.5-coder:7b | 4.7 GB | 32,768 | completion, tools, insert | none | Daily Code |
| qwen2.5-coder:14b | 9.0 GB | 32,768 | completion, tools, insert | none | Heavy Code |
| deepseek-r1:8b | 5.2 GB | 131,072 | tools, completion | yes | Math & Proofs |
| phi4-mini | 2.5 GB | 131,072 | completion, tools | none | Fast Logic |
| qwen3.5:9b | 6.6 GB | 262,144 | vision, tools, thinking | yes (default on) | Agentic Thinking |
| gemma4:e4b | 6.6 GB | 131,072 | vision, audio, tools, thinking | yes (default on) | Vision & Multimodal |
| gemma4:12b | 8.0 GB | 262,144 | vision, audio, tools, thinking | yes (default on) | Data & General |
| nomic-embed-text | 274 MB | 2,048 | embedding only | — | Embeddings |

Four rules follow from the table:

1. **The three qwen2.5-coder rows cap at 32,768 — below OpenCode's 64k
   floor.** They work, but long-repository context will truncate; use them
   for short scratch work, and route anything context-heavy to qwen3.5:9b
   or gemma4:12b (262,144 native).
2. **Thinking exists on four rows only**: deepseek-r1:8b, qwen3.5:9b and
   both gemma4 rows. The `think` field means nothing on qwen2.5-coder,
   phi4-mini or nomic-embed-text.
3. **Vision** (screenshots, image questions) needs qwen3.5:9b, gemma4:e4b
   or gemma4:12b; **audio** needs a gemma4 row; **embeddings** go through
   nomic-embed-text's `/api/embed` and never through `/api/chat`.
4. **One large model at a time.** 13.9 GB of RAM against a 9.0 GB largest
   model means concurrent loads evict each other; `ollama ps` and
   `ollama stop <tag>` are the controls.

## Commands

```shell
# inventory
ollama ls                        # installed models with sizes
ollama show qwen3.5:9b           # context, capabilities, thinking levels
ollama ps                        # what is loaded in RAM right now

# lifecycle
ollama pull gemma4:e4b           # download or update
ollama run qwen3.5:9b            # interactive chat; /bye to leave
ollama stop qwen3.5:9b           # unload from memory
ollama rm phi4-mini              # delete a model
OLLAMA_CONTEXT_LENGTH=64000 ollama serve   # start with OpenCode's floor

# drive this repository's agent from a local model
ollama launch opencode --model qwen3.5:9b
ollama launch opencode --config  # write the config without starting

# native API
curl http://localhost:11434/api/chat -d '{
  "model": "qwen3.5:9b",
  "messages": [{"role": "user", "content": "hello"}],
  "think": null, "stream": false}'
curl http://localhost:11434/api/show  -d '{"model": "qwen3.5:9b"}'
curl http://localhost:11434/api/embed -d '{
  "model": "nomic-embed-text", "input": "hello"}'

# OpenAI-compatible API (what the OpenCode provider calls)
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gemma4:12b",
       "messages": [{"role": "user", "content": "hello"}]}'
```

## Task → local model, with the exact setting and a refined prompt

Each row states the model, the exact setting and the prompt shape that
makes the task checkable. The prompt column shows the refinement, in this
repository's Goal / Files / Constraints / Verify format:

| Task | Exact model | Exact setting | Refined prompt shape |
| --- | --- | --- | --- |
| Syntax fix, typo, one-line edit | qwen2.5-coder:3b | `think: false`, ctx 32,768 (native cap) | Goal: fix the failing assertion in `X`. Files: `tests/.../test_X.py`. Constraints: no behaviour change elsewhere. Verify: `pytest tests/.../test_X.py -q` |
| Single-file edit, daily code | qwen2.5-coder:7b | `think: false`, ctx 32,768 | Goal / Files / Constraints / Verify as above, one file named exactly |
| Large code generation | qwen2.5-coder:14b | `think: false`, ctx 32,768 | Name the module, its public functions and the test file that must pass |
| Agentic multi-step work in OpenCode | qwen3.5:9b | `think: null` (default on), ctx 64,000 | Full Goal / Files / Constraints / Verify block; state the tip commit being worked on |
| Mathematics, proofs, hard reasoning | deepseek-r1:8b | `think: true`, ctx 64,000 | Ask for the derivation, then the code; keep the question self-contained |
| Fast logic, no reasoning needed | phi4-mini | no `think` field, ctx 64,000 | Well-specified lookup or transformation; one concept per question |
| Screenshot or image question | gemma4:12b (e4b if memory is tight) | `think: null`, ctx 64,000 | Name the image path and the decision to make from it |
| Data or general Q&A, audio input | gemma4:12b | `think: null`, ctx 64,000 | Ground the question in a file path; ask for the command that proves it |
| Embeddings / retrieval | nomic-embed-text | no chat; `/api/embed` only, ctx 2,048 | Batch the strings; never send them to `/api/chat` |

**Worked refinement.** Raw request: *"make the tests pass"*. Routed and
refined:

> Model: `qwen3.5:9b`, `think: null`, context 64,000.
> Goal: make the failing hash-run guard pass at `2df3da4`.
> Files: `scripts/check_advisories.py` (lines 41–43 only).
> Constraints: no other file changes; the comment run becomes a
> triple-quoted block exactly as the guard message demands; British
> English; two trailing newlines.
> Verify: `pytest tests/test_scripts/test_data_files.py -q` then the full
> suite.

The same discipline applies one tier up: on OpenCode and on Freebuff, when a
task arrives that suits a different row, either switch automatically or
state the exact model, its exact setting (effort or thinking level) and the
refined prompt for it before the task goes through.

## Sources

**Local machine, read 25 December 2026:** `ollama --version` (0.40.25),
`ollama list`, `ollama show` on all nine models, `ollama ps`,
`curl localhost:11434/api/version`, PowerShell `Win32_VideoController` and
`Win32_ComputerSystem`, and `~/.config/opencode/opencode.json`.

**Official documentation, retrieved 25 December 2026** (<https://docs.ollama.com>):
Quickstart, CLI Reference, Context length, Thinking, the OpenCode
integration page, and the API reference (`/api/chat`, `/api/show`,
`/api/embed`, OpenAI compatibility).

**Freebuff, checked 25 December 2026:** `freebuff.com/docs/models` and the
docs mirror — no Ollama content; the cloud/local split stated above is this
repository's own reading of the two tiers.
