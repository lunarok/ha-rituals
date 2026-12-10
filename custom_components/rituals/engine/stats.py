"""Statistics: regularity week by week, and load curves of the exercises."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, timedelta
from typing import Any

from .levels import level_names
from .model import Occurrence, QuotaPeriod
from .schedule import completion_counts, completion_rate, week_start


def week_starts(today: date, weeks: int) -> list[date]:
    """Mondays of the last ``weeks`` weeks, the current one last."""
    current = week_start(today)
    return [current - timedelta(weeks=n) for n in range(weeks - 1, -1, -1)]


def weekly_rates(occs: Iterable[Occurrence], starts: Sequence[date],
                 today: date) -> dict[str, Any]:
    """Completion rate of each week, overall and per ritual.

    Only tracked occurrences up to today count (as in the Week tab); a week
    where a ritual had nothing due gives ``None`` for it.
    """
    by_week: dict[date, list[Occurrence]] = defaultdict(list)
    first = starts[0] if starts else today
    for occ in occs:
        if not occ.tracked or occ.day > today or occ.day < first:
            continue
        by_week[week_start(occ.day)].append(occ)
    overall = [completion_rate(by_week.get(start, [])) for start in starts]
    rituals: dict[str, list[float | None]] = {}
    ids = sorted({o.ritual_id for week in by_week.values() for o in week})
    for ritual_id in ids:
        rituals[ritual_id] = [
            completion_rate([o for o in by_week.get(start, []) if o.ritual_id == ritual_id])
            for start in starts
        ]
    return {"weeks": [s.isoformat() for s in starts], "overall": overall, "rituals": rituals}


def day_list(today: date, days: int) -> list[date]:
    """The last ``days`` days, today last."""
    return [today - timedelta(days=n) for n in range(days - 1, -1, -1)]


def _weekly_quota_on(occ: Occurrence, day: date) -> tuple[int, int] | None:
    """(due, done) of a weekly quota on one day, or None if not proposed.

    Same as the day's rate sensor at the end of that day: proposed while not
    reached before that day; done if logged that day. A skip that day counts
    as not done.
    """
    monday = occ.day
    if not monday <= day < monday + timedelta(days=7):
        return None
    if day in occ.days_done:
        return 1, 1
    before = len([d for d in occ.days_done if d < day])
    if before >= occ.target:
        return None
    return 1, 0


def daily_rates(occs: Iterable[Occurrence], days: Sequence[date],
                today: date) -> dict[str, Any]:
    """Completion rate of each day, overall and per ritual.

    The rate of a day is the one ``sensor.rituals_<person>_today`` shows at
    the end of that day: timed occurrences and daily quotas of the day, plus
    the weekly quotas proposed that day.
    """
    wanted = set(days)
    timed: dict[date, list[Occurrence]] = defaultdict(list)
    weekly: list[Occurrence] = []
    for occ in occs:
        if not occ.tracked:
            continue
        if occ.quota is QuotaPeriod.WEEK:
            weekly.append(occ)
        elif occ.day in wanted and occ.day <= today:
            timed[occ.day].append(occ)

    def rate(day: date, ritual_id: str | None) -> float | None:
        if day > today:
            return None
        done, due = completion_counts(
            [o for o in timed.get(day, []) if ritual_id in (None, o.ritual_id)])
        for occ in weekly:
            if ritual_id in (None, occ.ritual_id) and (pair := _weekly_quota_on(occ, day)):
                due, done = due + pair[0], done + pair[1]
        return round(100 * done / due, 1) if due else None

    ids = sorted({o.ritual_id for o in weekly} | {o.ritual_id for v in timed.values() for o in v})
    return {
        "days": [d.isoformat() for d in days],
        "overall": [rate(d, None) for d in days],
        "rituals": {rid: [rate(d, rid) for d in days] for rid in ids},
    }


def load_series(exercise: Mapping[str, Any], state: Mapping[str, Any] | None,
                since: date | None = None) -> list[dict[str, Any]]:
    """One point per logged session: the load as a number, and the reps.

    ``value`` is what the curve draws: the weight or the seconds, the index
    of the level (0 = first), or the total reps for a bodyweight exercise.
    """
    load = exercise.get("load", {})
    kind = load.get("type")
    levels = level_names(load)
    points = []
    for entry in (state or {}).get("history", []):
        day = entry.get("date")
        if since and day and date.fromisoformat(day) < since:
            continue
        reps = [int(r) for r in entry.get("reps", [])]
        current = entry.get("load")
        if kind == "bodyweight":
            value: float | None = float(sum(reps))
        elif kind == "level":
            value = float(levels.index(current)) if current in levels else None
        else:
            try:
                value = float(current) if current is not None else None
            except (TypeError, ValueError):
                value = None
        points.append({"date": day, "load": current, "value": value,
                       "reps": reps, "total": sum(reps), "best": max(reps, default=0)})
    return points
