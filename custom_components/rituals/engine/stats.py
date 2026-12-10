"""Statistics: regularity week by week, and load curves of the exercises."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, timedelta
from typing import Any

from .levels import level_names
from .model import Occurrence
from .schedule import completion_rate, week_start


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
