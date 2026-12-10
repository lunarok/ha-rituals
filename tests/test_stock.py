"""Stock of an intake."""

from datetime import time

import pytest
from engine.model import Rhythm, RhythmKind
from engine.stock import days_left, status, takes_per_day


@pytest.mark.parametrize(("rhythm", "anchors", "expected"), [
    (Rhythm(kind=RhythmKind.DAILY, times=(time(8), time(20))), 0, 2),
    (Rhythm(kind=RhythmKind.DAILY), 1, 1),  # time from an anchor
    (Rhythm(kind=RhythmKind.WEEKDAYS, times=(time(8),), weekdays=frozenset({0, 2, 4})), 0, 3 / 7),
    (Rhythm(kind=RhythmKind.DAILY_QUOTA, target=3), 0, 3),
    (Rhythm(kind=RhythmKind.WEEKLY_QUOTA, target=2), 0, 2 / 7),
])
def test_takes_per_day(rhythm: Rhythm, anchors: int, expected: float) -> None:
    assert takes_per_day(rhythm, anchors) == pytest.approx(expected)


def test_days_left() -> None:
    assert days_left(30, 1, 2) == 15
    assert days_left(-3, 1, 2) == 0
    assert days_left(30, 0, 2) is None
    assert days_left(30, 1, 0) is None


def test_status() -> None:
    assert status(None, 1, 1)["quantity"] is None
    assert status(None, 1, 1)["low"] is False
    ok = status({"quantity": 30, "since": "2026-03-01"}, 1, 2, alert_days=7)
    assert (ok["days_left"], ok["low"], ok["since"]) == (15, False, "2026-03-01")
    low = status({"quantity": 10}, 1, 2, alert_days=7)
    assert (low["days_left"], low["low"]) == (5, True)
