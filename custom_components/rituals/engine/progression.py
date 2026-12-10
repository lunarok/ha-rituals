"""Double progression for strength exercises.

An exercise has a rep range [min, max] and a number of sets. Once every set
reaches ``max`` for ``sessions_at_top`` sessions in a row at the current
load, the engine *proposes* the next load step; the user decides.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from .levels import effective, level_names

Exercise = dict[str, Any]


def next_load(load: dict[str, Any], current: Any) -> Any | None:
    """Return the load one step above ``current``, or None if there is none."""
    kind = load.get("type")
    if kind == "weight":
        step = load.get("step") or 0
        return None if not step else round(float(current or 0) + step, 3)
    if kind == "level":
        levels = level_names(load)
        if current not in levels:
            return levels[0] if levels else None
        index = levels.index(current)
        return levels[index + 1] if index + 1 < len(levels) else None
    if kind == "time":
        step = load.get("step") or 0
        return None if not step else int(current or 0) + int(step)
    return None  # bodyweight: progression by variant, later


def at_top(exercise: Exercise, sets_done: Sequence[int]) -> bool:
    """Did this session hit the top of the range on every planned set?"""
    target_sets = int(exercise.get("sets", 1))
    top = int(exercise["reps"]["max"])
    return len(sets_done) >= target_sets and all(
        reps >= top for reps in sets_done[:target_sets]
    )


def should_progress(exercise: Exercise, sessions: Sequence[Sequence[int]]) -> bool:
    """Evaluate the double progression rule.

    ``sessions`` lists reps per set for the sessions done at the *current*
    load, oldest first.
    """
    rule = exercise.get("progression") or {}
    if rule.get("rule", "double") != "double":
        return False
    needed = max(1, int(rule.get("sessions_at_top", 2)))
    recent = list(sessions)[-needed:]
    return len(recent) == needed and all(at_top(exercise, s) for s in recent)


def proposal(exercise: Exercise, current_load: Any,
             sessions: Sequence[Sequence[int]]) -> dict[str, Any] | None:
    """Return ``{"from": ..., "to": ..., "reps": min}`` or None.

    With level variants, the rep range is the current level's, and ``reps``
    is the bottom of the next level's range (where to start again).
    """
    if not should_progress(effective(exercise, current_load), sessions):
        return None
    target = next_load(exercise.get("load") or {}, current_load)
    if target is None:
        return None
    return {"from": current_load, "to": target,
            "reps": effective(exercise, target)["reps"]["min"]}
