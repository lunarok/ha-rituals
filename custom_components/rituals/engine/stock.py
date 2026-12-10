"""Stock of an intake: how many takes are left, and when to renew.

The stock is a quantity in the intake's own unit (capsules, drops, ml…).
Each take uses ``per_take`` of it. How long it lasts depends on the rhythm:
the number of takes planned per day, averaged over the week.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .model import Occurrence, OccurrenceState, Rhythm, RhythmKind

DEFAULT_ALERT_DAYS = 7


def takes_per_day(rhythm: Rhythm, anchors: int = 0) -> float:
    """Takes planned per day, on average over a week."""
    times = len(rhythm.times) or anchors
    if rhythm.kind is RhythmKind.DAILY:
        return float(times)
    if rhythm.kind is RhythmKind.WEEKDAYS:
        return times * len(rhythm.weekdays) / 7
    if rhythm.kind is RhythmKind.DAILY_QUOTA:
        return float(rhythm.target)
    return rhythm.target / 7


def takes(occ: Occurrence) -> int:
    """Takes recorded on an occurrence (its count for a quota)."""
    if occ.quota is not None:
        return occ.count
    return 1 if occ.state in (OccurrenceState.DONE, OccurrenceState.PARTIAL) else 0


def days_left(quantity: float, per_take: float, per_day: float) -> float | None:
    """Days the stock lasts at the planned rhythm (None: not consumed)."""
    if per_take <= 0 or per_day <= 0:
        return None
    return max(0.0, quantity) / (per_take * per_day)


def status(state: Mapping[str, Any] | None, per_take: float, per_day: float,
           alert_days: int = DEFAULT_ALERT_DAYS) -> dict[str, Any]:
    """What the panel, the sensor and the notification show.

    ``quantity`` is None until the stock is first entered.
    """
    quantity = None if not state else state.get("quantity")
    left = None if quantity is None else days_left(float(quantity), per_take, per_day)
    return {
        "quantity": quantity,
        "since": None if not state else state.get("since"),
        "days_left": None if left is None else round(left, 1),
        "low": left is not None and left <= alert_days,
        "alert_days": alert_days,
        "per_take": per_take,
    }
