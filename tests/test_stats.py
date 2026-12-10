"""Statistics: weekly regularity and load curves."""

from datetime import date, datetime, time

from engine.model import Occurrence, OccurrenceState, QuotaPeriod
from engine.stats import load_series, week_starts, weekly_rates


def occ(ritual: str, day: date, state=OccurrenceState.DONE, **kw) -> Occurrence:
    return Occurrence(id=f"{ritual}:{day}", ritual_id=ritual, day=day,
                      due=datetime.combine(day, time(8)),
                      state=state, **kw)


def test_week_starts() -> None:
    assert week_starts(date(2026, 3, 4), 3) == [
        date(2026, 2, 16), date(2026, 2, 23), date(2026, 3, 2)]


def test_weekly_rates() -> None:
    today = date(2026, 3, 4)  # Wednesday
    starts = week_starts(today, 3)
    occs = [
        occ("a", date(2026, 2, 16)), occ("a", date(2026, 2, 17), OccurrenceState.MISSED),
        occ("a", date(2026, 2, 23)),
        occ("b", date(2026, 2, 24), OccurrenceState.SKIPPED),
        occ("a", date(2026, 3, 2)),
        occ("a", date(2026, 3, 5), OccurrenceState.PENDING),  # future: ignored
        occ("c", date(2026, 3, 2), tracked=False),  # untracked: ignored
        occ("a", date(2026, 2, 9)),  # before the period
    ]
    result = weekly_rates(occs, starts, today)
    assert result["weeks"] == ["2026-02-16", "2026-02-23", "2026-03-02"]
    assert result["overall"] == [50.0, 50.0, 100.0]
    assert result["rituals"] == {"a": [50.0, 100.0, 100.0], "b": [None, 0.0, None]}


def test_weekly_quota_counts_its_target() -> None:
    today = date(2026, 3, 8)
    quota = occ("q", date(2026, 3, 2), OccurrenceState.PENDING, quota=QuotaPeriod.WEEK,
                target=3, count=2)
    assert weekly_rates([quota], week_starts(today, 1), today)["overall"] == [66.7]


def test_load_series() -> None:
    history = {"history": [
        {"date": "2026-02-01", "load": 20, "reps": [10, 9]},
        {"date": "2026-02-08", "load": 22.5, "reps": [8, 8]},
    ]}
    weight = {"load": {"type": "weight", "unit": "kg"}}
    points = load_series(weight, history)
    assert [(p["value"], p["total"], p["best"]) for p in points] == [(20, 19, 10), (22.5, 16, 8)]
    assert len(load_series(weight, history, since=date(2026, 2, 5))) == 1
    level = {"load": {"type": "level", "levels": ["Knees", "Incline", "Floor"]}}
    levels = load_series(level, {"history": [
        {"date": "2026-02-01", "load": "Incline", "reps": [12]},
        {"date": "2026-02-02", "load": "Gone", "reps": [12]}]})
    assert [p["value"] for p in levels] == [1.0, None]
    body = load_series({"load": {"type": "bodyweight"}}, {"history": [
        {"date": "2026-02-01", "load": None, "reps": [10, 12]}]})
    assert body[0]["value"] == 22
    assert load_series(weight, None) == []


def test_daily_rates() -> None:
    from engine.stats import daily_rates, day_list
    today = date(2026, 3, 4)  # Wednesday
    days = day_list(today, 4)
    assert days == [date(2026, 3, 1), date(2026, 3, 2), date(2026, 3, 3), date(2026, 3, 4)]
    quota = occ("q", date(2026, 3, 2), OccurrenceState.PENDING, quota=QuotaPeriod.WEEK,
                target=2, count=1)
    quota.days_done = [date(2026, 3, 3)]
    occs = [
        occ("a", date(2026, 3, 1)), occ("a", date(2026, 3, 2), OccurrenceState.MISSED),
        occ("a", date(2026, 3, 3)), occ("a", date(2026, 3, 4), OccurrenceState.PENDING),
        quota,
    ]
    result = daily_rates(occs, days, today)
    # Mar 1: a done. Mar 2: a missed, quota proposed (not done). Mar 3: both done.
    # Mar 4: a pending, quota proposed (1 of 2 reached before, not done today).
    assert result["overall"] == [100.0, 0.0, 100.0, 0.0]
    assert result["rituals"]["q"] == [None, 0.0, 100.0, 0.0]
    assert result["rituals"]["a"] == [100.0, 0.0, 100.0, 0.0]
