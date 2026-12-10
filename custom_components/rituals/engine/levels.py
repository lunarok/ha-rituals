"""Levels of a ``level`` load: plain names, or variants with their own details.

A level is either a name (``"Knee push-ups"``) or an object::

    {"name": "Push-ups", "reps": {"min": 5, "max": 10},
     "instructions": "...", "media": "https://..."}

``reps``, ``instructions`` and ``media`` are optional; when given they replace
the exercise's own for as long as that level is the current load. Both forms
can be mixed in one list, so programs written before variants keep working.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

VARIANT_FIELDS = ("reps", "instructions", "media")


def level_name(level: Any) -> Any:
    """Name of one level (string or object)."""
    return level.get("name") if isinstance(level, Mapping) else level


def level_names(load: Mapping[str, Any]) -> list[Any]:
    """Ordered names of the levels of a load (empty for other load types)."""
    return [level_name(level) for level in load.get("levels") or []]


def level_spec(load: Mapping[str, Any], name: Any) -> Mapping[str, Any]:
    """The variant details of one level (empty when none or unknown)."""
    for level in load.get("levels") or []:
        if isinstance(level, Mapping) and level.get("name") == name:
            return level
    return {}


def effective(exercise: Mapping[str, Any], current: Any) -> dict[str, Any]:
    """The exercise as done at level ``current``: the variant's reps,
    instructions and media replace the exercise's own."""
    out = dict(exercise)
    load = exercise.get("load") or {}
    if load.get("type") != "level":
        return out
    spec = level_spec(load, current if current is not None else load.get("start"))
    for key in VARIANT_FIELDS:
        if spec.get(key) is not None:
            out[key] = spec[key]
    return out
