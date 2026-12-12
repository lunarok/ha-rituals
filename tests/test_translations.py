"""Every label must exist, non-empty, in every supported language."""

import json
import re
from pathlib import Path

import pytest
from engine.model import WEEKDAYS, RhythmKind, RitualKind
from engine.notify import DEFAULT_PROFILES
from engine.texts import (
    ASSIST_TEXTS,
    CALENDAR_TEXTS,
    LANGUAGES,
    NOTIFICATION_TEXTS,
    assist_texts,
    calendar_texts,
)

INTEGRATION = Path(__file__).parents[1] / "custom_components" / "rituals"
TRANSLATIONS = INTEGRATION / "translations"
REFERENCE = "en"
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")


def load(language: str) -> dict:
    return json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8"))


def flatten(tree: dict, prefix: str = "") -> dict[str, str]:
    flat: dict[str, str] = {}
    for key, value in tree.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flat.update(flatten(value, path))
        else:
            flat[path] = value
    return flat


def test_languages() -> None:
    assert set(LANGUAGES) == {"en", "fr", "de", "es", "id"}
    assert {p.stem for p in TRANSLATIONS.glob("*.json")} == set(LANGUAGES)


def test_strings_json_is_english() -> None:
    strings = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
    assert strings == load(REFERENCE)


@pytest.mark.parametrize("language", LANGUAGES)
def test_same_keys_as_reference(language: str) -> None:
    reference = flatten(load(REFERENCE))
    labels = flatten(load(language))
    missing = sorted(set(reference) - set(labels))
    extra = sorted(set(labels) - set(reference))
    assert not missing, f"{language}: missing {missing}"
    assert not extra, f"{language}: unknown keys {extra}"


@pytest.mark.parametrize("language", LANGUAGES)
def test_labels_are_non_empty_strings(language: str) -> None:
    for key, value in flatten(load(language)).items():
        assert isinstance(value, str), f"{language}: {key} is not a string"
        assert value.strip(), f"{language}: {key} is empty"


@pytest.mark.parametrize("language", LANGUAGES)
def test_placeholders_match_reference(language: str) -> None:
    reference = flatten(load(REFERENCE))
    for key, value in flatten(load(language)).items():
        assert set(PLACEHOLDER.findall(value)) == set(PLACEHOLDER.findall(reference[key])), (
            f"{language}: placeholders differ in {key}"
        )


@pytest.mark.parametrize(
    ("values", "path"),
    [
        ([k.value for k in RitualKind], ("selector", "kind", "options")),
        ([k.value for k in RhythmKind], ("selector", "rhythm", "options")),
        (list(DEFAULT_PROFILES), ("selector", "profile", "options")),
        (list(WEEKDAYS), ("selector", "weekday", "options")),
    ],
)
def test_every_engine_value_has_a_label(values: list[str], path: tuple[str, ...]) -> None:
    node = load(REFERENCE)
    for part in path:
        node = node[part]
    assert sorted(node) == sorted(values), f"{'.'.join(path)}"


@pytest.mark.parametrize("language", LANGUAGES)
def test_notification_texts(language: str) -> None:
    reference = NOTIFICATION_TEXTS[REFERENCE]
    texts = NOTIFICATION_TEXTS[language]
    assert set(texts) == set(reference)
    for key, value in texts.items():
        assert value.strip(), f"{language}: {key} is empty"
        assert set(PLACEHOLDER.findall(value)) == set(PLACEHOLDER.findall(reference[key]))


@pytest.mark.parametrize("language", LANGUAGES)
def test_braces_are_only_placeholders(language: str) -> None:
    """A stray brace breaks the frontend's message formatting."""
    for key, value in flatten(load(language)).items():
        rest = PLACEHOLDER.sub("", value)
        assert "{" not in rest and "}" not in rest, f"{language}: stray brace in {key}"


# -- panel and card texts (www/i18n) -----------------------------------------

PANEL_I18N = INTEGRATION / "www" / "i18n"


def load_panel(language: str) -> dict:
    return json.loads((PANEL_I18N / f"{language}.json").read_text(encoding="utf-8"))


def test_panel_languages() -> None:
    assert {p.stem for p in PANEL_I18N.glob("*.json")} == set(LANGUAGES)


@pytest.mark.parametrize("language", LANGUAGES)
def test_panel_texts(language: str) -> None:
    reference = load_panel(REFERENCE)
    texts = load_panel(language)
    assert set(texts) == set(reference)
    for key, value in texts.items():
        assert isinstance(value, str), key
        assert value.strip(), key
        assert set(PLACEHOLDER.findall(value)) == set(PLACEHOLDER.findall(reference[key])), key


def test_panel_keys_used_by_the_scripts_exist() -> None:
    reference = load_panel(REFERENCE)
    used = set()
    for script in (INTEGRATION / "www").glob("*.js"):
        used |= set(re.findall(r"\bt\(\"([a-z_]+)\"", script.read_text(encoding="utf-8")))
        used |= {f"{prefix}_{value}" for prefix, values in (
            ("tab", ["today", "tomorrow", "week", "sessions", "stats", "history"]),
            ("state", ["pending", "done", "partial", "snoozed", "skipped", "missed"]),
            ("kind", [k.value for k in RitualKind]),
            ("quota", ["day", "week"]),
        ) for value in values if f"`{prefix}_${{" in script.read_text(encoding="utf-8")}
    assert used, "no text found in the scripts"
    assert used <= set(reference), used - set(reference)


def test_program_error_codes_have_a_panel_text() -> None:
    """The editor shows ``err_<code>`` under the field for each program error."""
    source = (INTEGRATION / "engine" / "program.py").read_text(encoding="utf-8")
    codes = set(re.findall(r"Issue\([^,]+, \"([a-z_]+)\"", source))
    assert "level_keys" in codes
    missing = {code for code in codes if f"err_{code}" not in load_panel(REFERENCE)}
    assert not missing, missing


@pytest.mark.parametrize("language", LANGUAGES)
def test_calendar_texts(language: str) -> None:
    reference = CALENDAR_TEXTS[REFERENCE]
    texts = CALENDAR_TEXTS[language]
    assert set(texts) == set(reference)
    for key, value in texts.items():
        assert value.strip(), f"{language}: {key} is empty"
        assert set(PLACEHOLDER.findall(value)) == set(PLACEHOLDER.findall(reference[key]))
    assert calendar_texts(f"{language}-XX") is texts
    assert calendar_texts("xx") is CALENDAR_TEXTS["en"]


@pytest.mark.parametrize("language", LANGUAGES)
def test_assist_texts(language: str) -> None:
    """Spoken answers of the intents."""
    reference = ASSIST_TEXTS[REFERENCE]
    texts = ASSIST_TEXTS[language]
    assert set(texts) == set(reference)
    for key, value in texts.items():
        assert value.strip(), f"{language}: {key} is empty"
        assert set(PLACEHOLDER.findall(value)) == set(PLACEHOLDER.findall(reference[key]))
    assert assist_texts(f"{language}-XX") is texts
    assert assist_texts("xx") is ASSIST_TEXTS["en"]
