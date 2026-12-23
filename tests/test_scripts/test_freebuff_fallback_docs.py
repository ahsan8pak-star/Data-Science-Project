"""
Offline guards for the Freebuff (Buffy) fallback section in both AGENTS.md
files.

The fallback model list, the thinking-level ladder and the retrieval date
come from an external catalogue, so the repository cannot recompute them.
These checks pin the recorded snapshot and fail when either document drifts
from the pinned facts or from the other document.

No network call is made: only the two Markdown files are read.
"""

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ROOT_AGENTS = REPO_ROOT / "AGENTS.md"
DETAILED_AGENTS = REPO_ROOT / "agentic_models" / "AGENTS.md"

RETRIEVED = "23 December 2026"

LADDER_LABELS = {
    "minimal": "Instant",
    "low": "Low",
    "medium": "Balanced",
    "high": "High",
    "xhigh": "Extra high",
    "max": "Max",
    "ultra": "Ultra",
}

MODEL_LEVELS = {
    "DeepSeek V4.1 Flash": (
        "Instant, Balanced, High, Max (`minimal`, `low`, `high`, `max`)"
    ),
    "MiMo v2.6 Flash Fast": "fixed, no ladder",
    "GLM 5.3 Flash": "Low, High (default High)",
    "Muse Spark 1.3": "Low, Balanced, High (default High)",
    "Solar Pro 4": "fixed",
    "Solar Mini 4.5": "fixed",
    "GPT-6 Luna": "Low, Balanced, High, Extra high (default High)",
    "Gemini 4 Argon": "Low, Balanced, High (default Balanced)",
    "GPT-6.1 Terra": "Low, Balanced, High (default Balanced)",
    "GPT-6.1 Sol": "Low, Balanced, High (default Balanced)",
    "Gemini 3.8 Flash": "High only (fixed)",
}

TRAINING_MODELS = {
    "DeepSeek V4.1 Flash",
    "Muse Spark 1.3",
    "Solar Pro 4",
    "Solar Mini 4.5",
}


def _section(text, prefix):
    """Return the level-two section whose heading starts with the prefix."""
    for block in re.split(r"(?m)^(?=## )", text):
        if block.startswith(f"## {prefix}"):
            return block
    raise AssertionError(f"no section starts with '## {prefix}'")


def _flat(text):
    return " ".join(text.split())


def _table(section, first_header):
    """Return the pipe table starting with that first header cell as dicts."""
    lines = section.splitlines()
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.startswith(f"| {first_header} |")
        ),
        None,
    )
    assert start is not None, f"no table starts with '| {first_header} |'"
    assert lines[start + 1].startswith("| ---"), "table header has no separator"
    header = [cell.strip() for cell in lines[start].strip("|").split("|")]
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        assert len(cells) == len(header), f"table row width drifted: {line}"
        rows.append(dict(zip(header, cells)))
    return rows


def _model_sentences(root_section):
    """Split the root Models bullet into its flat sentences."""
    bullet = (
        _flat(root_section)
        .split("**Models:**", 1)[1]
        .split("- **Privacy:**", 1)[0]
    )
    return [part.strip() for part in bullet.split(". ") if part.strip()]


def _model_sentence(sentences, name):
    matches = [sentence for sentence in sentences if name in sentence]
    assert matches, f"root summary has no sentence for {name}"
    return matches[0]


@pytest.fixture(scope="module")
def root_section():
    return _section(
        ROOT_AGENTS.read_text(encoding="utf-8"), "Freebuff fallback"
    )


@pytest.fixture(scope="module")
def detailed_section():
    return _section(
        DETAILED_AGENTS.read_text(encoding="utf-8"),
        "Buffy (Freebuff) fallback",
    )


@pytest.fixture(scope="module")
def level_rows(detailed_section):
    return _table(detailed_section, "Rung")


@pytest.fixture(scope="module")
def models(detailed_section):
    return {row["Model"]: row for row in _table(detailed_section, "Model")}


class TestPinnedSnapshot:
    """The dated facts and the ladder must not drift."""

    def test_root_points_to_the_detailed_section(self, root_section):
        root_flat = _flat(root_section)
        assert "`agentic_models/AGENTS.md`" in root_flat
        assert '§"Buffy (Freebuff) fallback"' in root_flat

    def test_retrieval_date_is_pinned(self, detailed_section):
        dates = re.findall(
            r"Retrieved (\d{1,2} [A-Z][a-z]+ \d{4})", detailed_section
        )
        assert dates == [RETRIEVED], (
            f"retrieval date is {dates}, expected [{RETRIEVED!r}]"
        )

    def test_level_table_pins_ladder_and_labels(self, level_rows):
        rungs = [row["Rung"].strip("`") for row in level_rows]
        assert rungs == list(LADDER_LABELS)
        for row, label in zip(level_rows, LADDER_LABELS.values()):
            shown = row["Picker label"].replace("*", "")
            assert shown.startswith(label), (
                f"{row['Rung']} label drifted: {shown}"
            )

    def test_model_table_pins_names_and_levels(self, models):
        assert list(models) == list(MODEL_LEVELS)
        levels = {
            name: row["Thinking levels"] for name, row in models.items()
        }
        assert levels == MODEL_LEVELS


class TestCrossDocumentAgreement:
    """Facts stated in the root section must match the detailed section."""

    def test_root_ladder_matches_detailed_table(self, root_section, level_rows):
        root_flat = _flat(root_section)
        marker = "**Levels, low to high:**"
        assert marker in root_flat, "root ladder sentence is missing"
        sentence = root_flat.split(marker, 1)[1].split(". ", 1)[0]
        root_rungs = re.findall(r"`([^`]+)`", sentence)
        detailed_rungs = [row["Rung"].strip("`") for row in level_rows]
        assert root_rungs == detailed_rungs

    def test_root_model_summary_agrees_with_detailed_rows(
        self, root_section, models
    ):
        sentences = _model_sentences(root_section)

        deepseek = _model_sentence(sentences, "DeepSeek V4.1 Flash")
        row = models["DeepSeek V4.1 Flash"]
        assert row["Inputs"].replace(", ", " + ") in deepseek
        assert row["Context"] in deepseek
        levels = row["Thinking levels"].split(" (")[0].replace(", ", " / ")
        assert levels in deepseek
        assert "free" in deepseek.lower()
        assert row["Access"].lower().startswith("free")

        mimo = _model_sentence(sentences, "MiMo v2.6 Flash Fast")
        row = models["MiMo v2.6 Flash Fast"]
        assert row["Inputs"].replace(", ", " + ") in mimo
        assert row["Thinking levels"].split(",")[0] in mimo
        assert "free" in mimo.lower()
        assert row["Access"].lower().startswith("free")

        muse = _model_sentence(sentences, "Muse Spark 1.3")
        row = models["Muse Spark 1.3"]
        assert row["Inputs"] == "text only" and "no images" in muse
        assert row["Context"].startswith("1,000,000") and "1M" in muse
        assert "free" in muse.lower()
        assert row["Access"].lower().startswith("free")

        glm = _model_sentence(sentences, "GLM 5.3 Flash")
        row = models["GLM 5.3 Flash"]
        assert "image" in row["Inputs"] and "images" in glm
        assert row["Context"] == "1,000,000" and "1M" in glm
        assert "saved picks" in row["Access"] and "saved picks" in glm
        retired = (
            r"retired from the catalog(ue)? (?:since )?6 Nov(?:ember)? 2026"
        )
        assert re.search(retired, glm) and re.search(retired, row["Access"])

        argon = _model_sentence(sentences, "Gemini 4 Argon")
        row = models["Gemini 4 Argon"]
        inputs = row["Inputs"].split(", ")
        root_inputs = ", ".join(inputs[:-1]) + " and " + inputs[-1]
        assert root_inputs in argon
        assert row["Access"].startswith("Premium")
        assert "premium" in argon.lower()

        solars = _model_sentence(sentences, "Solar Pro 4")
        for name in ("Solar Pro 4", "Solar Mini 4.5"):
            assert models[name]["Inputs"] == "text only"
            assert "Limited-time free promotion" in models[name]["Access"]
        assert "Mini 4.5" in solars and "text-only" in solars
        assert "promotions" in solars

    def test_privacy_summary_agrees_between_docs(
        self, root_section, detailed_section, models
    ):
        table_training = {
            name for name, row in models.items()
            if "train" in row["Access"].lower()
        }
        assert table_training == TRAINING_MODELS
        premium_rows = {
            name for name, row in models.items()
            if row["Access"].startswith("Premium")
        }
        service_models = set(models) - table_training
        assert service_models == {
            "MiMo v2.6 Flash Fast", "GLM 5.3 Flash",
        } | premium_rows

        detailed_flat = _flat(detailed_section)
        assert "**Privacy.**" in detailed_flat
        privacy = detailed_flat.split("**Privacy.**", 1)[1].split(
            "Rule 6", 1
        )[0]
        assert "are marked `training`;" in privacy
        assert "are marked `service`" in privacy
        training_part = privacy.split("are marked `training`;", 1)[0]
        service_part = privacy.split("are marked `training`;", 1)[1].split(
            "are marked `service`", 1
        )[0]
        named_training = {name for name in models if name in training_part}
        assert named_training == table_training
        for name in service_models:
            token = (
                "both GPT-6.1 rows" if name.startswith("GPT-6.1 ") else name
            )
            assert token in service_part, (
                f"detailed privacy lost {name} as service"
            )

        root_privacy = (
            _flat(root_section)
            .split("**Privacy:**", 1)[1]
            .split("Never put", 1)[0]
        )
        assert "may train on" in root_privacy
        root_training = root_privacy.split("may train on", 1)[0]
        for name in table_training:
            token = "both Solars" if name.startswith("Solar ") else name
            assert token in root_training, (
                f"root privacy lost {name} as training"
            )
        assert not any(
            token in root_training for token in ("MiMo", "GLM", "premium")
        )
        root_service = root_privacy.split("may train on", 1)[1]
        for token in ("MiMo v2.6 Flash Fast", "GLM 5.3 Flash", "premium rows"):
            assert token in root_service, (
                f"root privacy lost service token: {token}"
            )

    def test_task_guidance_agrees_between_docs(
        self, root_section, detailed_section
    ):
        task_rows = _table(detailed_section, "Task")
        syntax = next(
            row for row in task_rows if "syntax" in row["Task"].lower()
        )
        hard = next(
            row for row in task_rows if "hard bug" in row["Task"].lower()
        )
        assert "Instant" in syntax["Level"]
        assert "Max" in hard["Level"]
        root_flat = _flat(root_section)
        instant_part = root_flat.split("**Instant**", 1)[1].split(
            "**Balanced", 1
        )[0]
        assert "syntax sorting" in instant_part
        max_part = root_flat.split("**Max**", 1)[1].split("Never", 1)[0]
        assert "hard bugs" in max_part

