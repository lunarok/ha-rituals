"""User guide and release notes must exist in every language, in step."""

import importlib.util
import json
import re
from pathlib import Path

import pytest
from engine.texts import LANGUAGES

ROOT = Path(__file__).parents[1]
GUIDES = ROOT / "docs" / "user-guide"
RELEASES = ROOT / "docs" / "releases"
MANIFEST = ROOT / "custom_components" / "rituals" / "manifest.json"
HEADING = re.compile(r"^(#{1,6}) ", re.MULTILINE)
TABLE_ROW = re.compile(r"^\|.*\|$", re.MULTILINE)
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)?\b")
CODE = re.compile(r"`[^`]+`")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def figures(text: str) -> list[str]:
    rows = TABLE_ROW.findall(text)
    return [n.replace(",", ".") for row in rows for n in NUMBER.findall(row)]


# -- user guide -------------------------------------------------------------


def test_one_guide_per_language() -> None:
    assert {p.stem for p in GUIDES.glob("*.md")} == set(LANGUAGES)


@pytest.mark.parametrize("language", LANGUAGES)
def test_guide_structure_matches_english(language: str) -> None:
    en, other = read(GUIDES / "en.md"), read(GUIDES / f"{language}.md")
    assert HEADING.findall(other) == HEADING.findall(en), "headings differ"
    assert len(TABLE_ROW.findall(other)) == len(TABLE_ROW.findall(en)), "tables differ"
    assert figures(other) == figures(en), "figures in tables differ"


@pytest.mark.parametrize("language", LANGUAGES)
def test_guide_names_the_same_entities_and_services(language: str) -> None:
    def code(text: str) -> set[str]:
        return {c for c in CODE.findall(text) if c.startswith(("`rituals.", "`person"))}

    assert code(read(GUIDES / f"{language}.md")) == code(read(GUIDES / "en.md"))


# -- release notes ----------------------------------------------------------

RELEASE_DIRS = sorted(p for p in RELEASES.iterdir() if p.is_dir())


def test_releases_are_folders() -> None:
    assert not list(RELEASES.glob("*.md")), "use docs/releases/vX.Y.Z/<lang>.md"


@pytest.mark.parametrize("folder", RELEASE_DIRS, ids=lambda p: p.name)
def test_release_notes_in_every_language(folder: Path) -> None:
    assert {p.stem for p in folder.glob("*.md")} == set(LANGUAGES)
    en = read(folder / "en.md")
    for language in LANGUAGES:
        text = read(folder / f"{language}.md")
        assert text.strip(), f"{folder.name}/{language}.md is empty"
        assert HEADING.findall(text) == HEADING.findall(en), f"{language}: headings differ"


def test_manifest_version_has_release_notes() -> None:
    version = json.loads(read(MANIFEST))["version"]
    assert (RELEASES / f"v{version}").is_dir(), (
        f"write docs/releases/v{version}/<lang>.md for the version in manifest.json"
    )


def test_release_notes_script_assembles_all_languages() -> None:
    spec = importlib.util.spec_from_file_location("release_notes", ROOT / "scripts" /
                                                  "release_notes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert set(module.LANGUAGES) == set(LANGUAGES)
    version = json.loads(read(MANIFEST))["version"]
    body = module.assemble(f"v{version}")
    assert body.count("<details>") == len(LANGUAGES) - 1


# -- Assist example sentences -------------------------------------------------

SENTENCES = ROOT / "docs" / "custom_sentences"
INTENTS = {"RitualsComplete", "RitualsSkip", "RitualsSnooze", "RitualsStatus",
           "RitualsRestock"}


@pytest.mark.parametrize("language", LANGUAGES)
def test_custom_sentences(language: str) -> None:
    """One example file per language, covering every intent of intent.py."""
    yaml = pytest.importorskip("yaml")
    data = yaml.safe_load(read(SENTENCES / language / "rituals.yaml"))
    assert data["language"] == language
    assert set(data["intents"]) == INTENTS
    source = read(ROOT / "custom_components" / "rituals" / "intent.py")
    for name in INTENTS:
        assert f'"{name}"' in source
