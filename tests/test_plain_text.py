"""Markdown instructions turned into plain text (calendar, Assist)."""

import pytest
from engine.texts import plain_text


@pytest.mark.parametrize(("markdown", "text"), [
    ("**bold** and __bold__", "bold and bold"),
    ("*italic* and _italic_", "italic and italic"),
    ("- one\n* two\n+ three", "- one\n- two\n- three"),
    ("1. first\n2. **second**", "1. first\n2. second"),
    ("  - nested", "  - nested"),
    ("[Video](https://example.org/v)", "Video (https://example.org/v)"),
    ("[https://example.org](https://example.org)", "https://example.org"),
    ("### Warm-up ###", "Warm-up"),
    ("# Title\ntext", "Title\ntext"),
    ("> **Careful**: no pain", "Careful: no pain"),
    ("`code` ~~old~~", "code old"),
    ("<b>raw</b> html", "raw html"),
    ("a\n\n\n\nb", "a\n\nb"),
    ("snake_case and 2*3*4", "snake_case and 2*3*4"),
    ("---\nafter rule", "after rule"),
])
def test_plain_text(markdown: str, text: str) -> None:
    assert plain_text(markdown) == text


def test_empty() -> None:
    assert plain_text(None) == ""
    assert plain_text("") == ""
