"""
Offline guards for the local Ollama tier documents.

`agentic_models/OLLAMA.md` is the reference for the local tier, with
summary sections in both AGENTS.md files and a routing rule in
`agentic_models/TASK_MODEL_GUIDE.md`. The inventory, capabilities and
context figures were measured from the machine on 25 December 2026, so
the repository cannot recompute them; these checks pin the recorded
snapshot and fail when a document drifts from the pinned facts or from
the others.

No network call is made and no Ollama server is required: only the four
Markdown files are read.
"""

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
OLLAMA_MD = REPO_ROOT / "agentic_models" / "OLLAMA.md"
ROOT_AGENTS = REPO_ROOT / "AGENTS.md"
DETAILED_AGENTS = REPO_ROOT / "agentic_models" / "AGENTS.md"
TASK_GUIDE = REPO_ROOT / "agentic_models" / "TASK_MODEL_GUIDE.md"

VERIFIED = "25 December 2026"

# (model tag, size, native context, capabilities, thinking, role label)
MODEL_ROWS = [
    ("qwen2.5-coder:3b", "1.9 GB", "32,768",
     "completion, tools, insert", "none", "Fast Scratch"),
    ("qwen2.5-coder:7b", "4.7 GB", "32,768",
     "completion, tools, insert", "none", "Daily Code"),
    ("qwen2.5-coder:14b", "9.0 GB", "32,768",
     "completion, tools, insert", "none", "Heavy Code"),
    ("deepseek-r1:8b", "5.2 GB", "131,072",
     "tools, completion", "yes", "Math & Proofs"),
    ("phi4-mini", "2.5 GB", "131,072",
     "completion, tools", "none", "Fast Logic"),
    ("qwen3.5:9b", "6.6 GB", "262,144",
     "vision, tools, thinking", "yes (default on)", "Agentic Thinking"),
    ("gemma4:e4b", "6.6 GB", "131,072",
     "vision, audio, tools, thinking", "yes (default on)",
     "Vision & Multimodal"),
    ("gemma4:12b", "8.0 GB", "262,144",
     "vision, audio, tools, thinking", "yes (default on)",
     "Data & General"),
    ("nomic-embed-text", "274 MB", "2,048",
     "embedding only", "—", "Embeddings"),
]

THINKING_ROWS = [
    "deepseek-r1:8b",
    "qwen3.5:9b",
    "gemma4:e4b",
    "gemma4:12b",
]

REQUIRED_COMMANDS = [
    "ollama ls",
    "ollama show qwen3.5:9b",
    "ollama ps",
    "ollama pull gemma4:e4b",
    "ollama run qwen3.5:9b",
    "ollama stop qwen3.5:9b",
    "ollama rm phi4-mini",
    "OLLAMA_CONTEXT_LENGTH=64000 ollama serve",
    "ollama launch opencode --model qwen3.5:9b",
    "/api/chat",
    "/api/show",
    "/api/embed",
    "/v1/chat/completions",
]

DISCIPLINE_TOKENS = [
    "exact model",
    "exact setting",
    "refined prompt",
    "Goal / Files / Constraints / Verify",
]


def _flat(text):
    return " ".join(text.split())


def _section(text, prefix):
    """Return the level-two section whose heading starts with the prefix."""
    for block in re.split(r"(?m)^(?=## )", text):
        if block.startswith(f"## {prefix}"):
            return block
    raise AssertionError(f"no section starts with '## {prefix}'")


@pytest.fixture(scope="module")
def ollama_text():
    assert OLLAMA_MD.is_file(), "agentic_models/OLLAMA.md is missing"
    return OLLAMA_MD.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def ollama_flat(ollama_text):
    return _flat(ollama_text)


@pytest.fixture(scope="module")
def model_rows(ollama_text):
    """Parse the nine-model table into (tag, size, ctx, thinking, role)."""
    lines = ollama_text.splitlines()
    start = next(
        (i for i, line in enumerate(lines)
         if line.startswith("| Model | Size | Native ctx |")),
        None,
    )
    assert start is not None, "the installed-model table is missing"
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        assert len(cells) == 6, f"model table row width drifted: {line}"
        tag, size, ctx, caps, thinking, role = cells
        role_label = role.split("(")[0].strip()
        rows.append((tag, size, ctx, caps, thinking, role_label))
    return rows


class TestPinnedSnapshot:
    """The dated measurement and the nine-model inventory must not drift."""

    def test_verification_date_is_pinned(self, ollama_flat):
        dates = re.findall(r"(\d{1,2} [A-Z][a-z]+ \d{4})", ollama_flat)
        assert VERIFIED in dates, (
            f"{VERIFIED} is no longer recorded in OLLAMA.md"
        )

    def test_server_and_version_are_recorded(self, ollama_flat):
        assert "0.40.25" in ollama_flat, "the Ollama version is not pinned"
        assert "localhost:11434" in ollama_flat, "the server port is missing"

    def test_the_nine_models_are_pinned(self, model_rows):
        assert model_rows == MODEL_ROWS, (
            "the installed-model table drifted from the 25 December 2026 "
            "measurement"
        )

    def test_capabilities_are_pinned(self, ollama_text):
        assert "vision, audio, tools, thinking" in ollama_text, (
            "the gemma4 capability row drifted"
        )
        assert "embedding only" in ollama_text, (
            "nomic-embed-text must stay marked embedding only"
        )

    def test_commands_are_present(self, ollama_flat):
        missing = [c for c in REQUIRED_COMMANDS if c not in ollama_flat]
        assert missing == [], f"OLLAMA.md lost command(s): {missing}"


class TestSettingsAndLimits:
    """The context, thinking and capability rules are the usable facts."""

    def test_context_default_and_floor_are_stated(self, ollama_flat):
        assert "4k" in ollama_flat, "the 4k default context is not stated"
        assert "64,000" in ollama_flat, "the OpenCode context floor is gone"
        assert "been set to 64,000 as of 25 December 2026" in ollama_flat, (
            "the unset machine context must be stated honestly"
        )

    def test_the_coder_rows_are_marked_below_the_floor(self, ollama_flat):
        assert "below OpenCode's 64k floor" in ollama_flat, (
            "the 32,768 cap on qwen2.5-coder must be called out"
        )

    def test_thinking_rows_are_exactly_four(self, ollama_flat):
        for tag in THINKING_ROWS:
            assert tag in ollama_flat, f"{tag} lost its thinking row"
        assert "four rows only" in ollama_flat or (
            "four thinking rows" in ollama_flat
        ), "the count of thinking-capable rows must be stated"
        assert "no thinking" in ollama_flat, (
            "phi4-mini's lack of thinking must be stated"
        )

    def test_embeddings_never_use_chat(self, ollama_flat):
        assert "never through `/api/chat`" in ollama_flat, (
            "nomic-embed-text must be barred from /api/chat"
        )


class TestCrossDocumentAgreement:
    """Each summary must point at the reference and carry the rule."""

    def test_root_section_points_at_the_reference(self):
        text = ROOT_AGENTS.read_text(encoding="utf-8")
        section = _flat(_section(text, "Ollama local fallback"))
        assert "agentic_models/OLLAMA.md" in section
        assert "Routing discipline" in section

    def test_detailed_section_points_at_the_reference(self):
        text = DETAILED_AGENTS.read_text(encoding="utf-8")
        section = _flat(_section(text, "Ollama local tier"))
        assert "agentic_models/OLLAMA.md" in section
        assert VERIFIED in section, "the detailed section lost the date"
        assert "Routing discipline" in section

    def test_all_four_documents_state_the_rule(self, ollama_flat):
        for path in (OLLAMA_MD, ROOT_AGENTS, DETAILED_AGENTS, TASK_GUIDE):
            flat = _flat(path.read_text(encoding="utf-8"))
            missing = [t for t in DISCIPLINE_TOKENS if t not in flat]
            assert missing == [], (
                f"{path.name} is missing the routing rule: {missing}"
            )

    def test_task_guide_section_is_renumbered(self):
        text = TASK_GUIDE.read_text(encoding="utf-8")
        assert "## 8. Local Ollama tier" in text, (
            "TASK_MODEL_GUIDE.md lost its local-tier section"
        )
        assert "## 9. Sources" in text, (
            "the Sources section must follow the new section 8"
        )
        assert "## 8. Sources" not in text, "Sources still carries the old 8"

    def test_freebuff_and_ollama_stay_separate_tiers(self, ollama_flat):
        assert "Freebuff does not document Ollama" in ollama_flat, (
            "the cloud/local tier split must stay stated"
        )

