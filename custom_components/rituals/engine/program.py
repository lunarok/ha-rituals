"""Workout programs (JSON) and the state of each exercise.

A program is a plain JSON document::

    {"name": "Full body A", "rest_seconds": 90, "blocks": [
        {"id": "A", "type": "superset", "exercises": [
            {"id": "squat", "name": "Squat", "sets": 4,
             "reps": {"min": 8, "max": 15},
             "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20},
             "progression": {"rule": "double", "sessions_at_top": 2},
             "instructions": "...", "media": "https://..."}]}]}

Load types: ``weight`` (unit, step), ``level`` (ordered ``levels``),
``bodyweight`` (no load), ``time`` (seconds per set, step). ``start`` is the
initial load (first level by default). For ``time``, reps are seconds.

Fixed reps (``"reps": {"min": 12, "max": 12}``) are allowed: the load goes
up after ``sessions_at_top`` sessions at 12 on every set.

Optional:

- ``rest_seconds`` on a block or an exercise (whole seconds ≥ 0). The rest
  after an exercise is its own ``rest_seconds``, else its block's, else the
  program's. In a superset or a circuit, the rest comes after the last
  exercise of the round: the others are chained without rest unless they set
  their own ``rest_seconds``.
- ``"per_side": true`` on a unilateral exercise: reps are per side. A set is
  logged as ``[left, right]`` (or one number for both sides) and the double
  progression follows the weaker side.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from datetime import date
from typing import Any

from .progression import proposal

LOAD_TYPES = ("weight", "level", "bodyweight", "time")
BLOCK_TYPES = ("single", "superset", "circuit")
WEIGHT_UNITS = ("kg", "lb")


class ProgramError(ValueError):
    """Invalid program; ``errors`` lists every problem found."""

    def __init__(self, errors: list[str]) -> None:
        """Initialize."""
        super().__init__("; ".join(errors))
        self.errors = errors


def _int(value: Any, minimum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def _number(value: Any) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def validate_program(data: Any) -> dict[str, Any]:
    """Check a program and return it normalized (defaults filled in)."""
    errors: list[str] = []
    if not isinstance(data, Mapping):
        raise ProgramError(["the program must be a JSON object"])
    program: dict[str, Any] = {
        "name": data.get("name"),
        "rest_seconds": data.get("rest_seconds", 90),
        "blocks": [],
    }
    if not isinstance(program["name"], str) or not program["name"].strip():
        errors.append("name: required text")
    if not _int(program["rest_seconds"], 0):
        errors.append("rest_seconds: whole number of seconds")
    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errors.append("blocks: at least one block")
        blocks = []
    seen: set[str] = set()
    for b_index, block in enumerate(blocks):
        where = f"blocks[{b_index}]"
        if not isinstance(block, Mapping):
            errors.append(f"{where}: object expected")
            continue
        out_block = {
            "id": str(block.get("id", b_index + 1)),
            "type": block.get("type", "single"),
            "exercises": [],
        }
        if "rest_seconds" in block:
            out_block["rest_seconds"] = block["rest_seconds"]
            if not _int(block["rest_seconds"], 0):
                errors.append(f"{where}.rest_seconds: whole number of seconds ≥ 0")
        if out_block["type"] not in BLOCK_TYPES:
            errors.append(f"{where}.type: one of {', '.join(BLOCK_TYPES)}")
        exercises = block.get("exercises")
        if not isinstance(exercises, list) or not exercises:
            errors.append(f"{where}.exercises: at least one exercise")
            exercises = []
        for e_index, exercise in enumerate(exercises):
            out = _validate_exercise(exercise, f"{where}.exercises[{e_index}]", errors)
            if out is None:
                continue
            if out["id"] in seen:
                errors.append(f"{where}.exercises[{e_index}].id: '{out['id']}' used twice")
            seen.add(out["id"])
            out_block["exercises"].append(out)
        program["blocks"].append(out_block)
    if errors:
        raise ProgramError(errors)
    return program


def _validate_exercise(exercise: Any, where: str, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(exercise, Mapping):
        errors.append(f"{where}: object expected")
        return None
    out = dict(exercise)
    ex_id = exercise.get("id")
    if not isinstance(ex_id, str) or not ex_id.strip() or "|" in ex_id:
        errors.append(f"{where}.id: required text (without '|')")
    if not isinstance(exercise.get("name", ex_id), str):
        errors.append(f"{where}.name: text")
    out.setdefault("name", ex_id)
    out.setdefault("sets", 3)
    if not _int(out["sets"], 1):
        errors.append(f"{where}.sets: whole number ≥ 1")
    reps = exercise.get("reps")
    if not (isinstance(reps, Mapping) and _int(reps.get("min"), 1)
            and _int(reps.get("max"), 1) and reps["min"] <= reps["max"]):
        errors.append(f"{where}.reps: {{\"min\": n, \"max\": m}} with 1 ≤ n ≤ m")
    load = dict(exercise.get("load") or {"type": "bodyweight"})
    kind = load.get("type")
    if kind not in LOAD_TYPES:
        errors.append(f"{where}.load.type: one of {', '.join(LOAD_TYPES)}")
    elif kind == "weight":
        load.setdefault("unit", "kg")
        if load["unit"] not in WEIGHT_UNITS:
            errors.append(f"{where}.load.unit: kg or lb")
        if not _number(load.get("step")) or load["step"] <= 0:
            errors.append(f"{where}.load.step: positive number")
        load.setdefault("start", 0)
        if not _number(load["start"]) or load["start"] < 0:
            errors.append(f"{where}.load.start: number ≥ 0")
    elif kind == "level":
        levels = load.get("levels")
        if not (isinstance(levels, list) and levels
                and all(isinstance(x, str) and x for x in levels)
                and len(set(levels)) == len(levels)):
            errors.append(f"{where}.load.levels: list of distinct names")
        else:
            load.setdefault("start", levels[0])
            if load["start"] not in levels:
                errors.append(f"{where}.load.start: one of the levels")
    elif kind == "time":
        load.setdefault("step", 5)
        if not _int(load["step"], 1):
            errors.append(f"{where}.load.step: whole number of seconds")
        load.setdefault("start", None)
    out["load"] = load
    rule = dict(exercise.get("progression") or {})
    rule.setdefault("rule", "double")
    rule.setdefault("sessions_at_top", 2)
    if rule["rule"] not in ("double", "none") or not _int(rule["sessions_at_top"], 1):
        errors.append(f"{where}.progression: rule double|none, sessions_at_top ≥ 1")
    out["progression"] = rule
    if "rest_seconds" in exercise and not _int(exercise["rest_seconds"], 0):
        errors.append(f"{where}.rest_seconds: whole number of seconds ≥ 0")
    if not isinstance(exercise.get("per_side", False), bool):
        errors.append(f"{where}.per_side: true or false")
    out["per_side"] = bool(exercise.get("per_side", False))
    return out


def exercises(program: Mapping[str, Any]) -> Iterator[dict[str, Any]]:
    """All exercises of a program, in order."""
    for block in program.get("blocks", []):
        yield from block.get("exercises", [])


def rest_after(program: Mapping[str, Any], exercise_id: str) -> int:
    """Rest in seconds after a set of this exercise (see module docstring)."""
    default = int(program.get("rest_seconds", 90))
    for block in program.get("blocks", []):
        chained = block.get("exercises", [])
        for index, exercise in enumerate(chained):
            if exercise["id"] != exercise_id:
                continue
            if "rest_seconds" in exercise:
                return int(exercise["rest_seconds"])
            last = index == len(chained) - 1
            if block.get("type", "single") != "single" and not last:
                return 0  # superset / circuit: chain to the next exercise
            return int(block.get("rest_seconds", default))
    return default


SECONDS_PER_REP = 4  # rough pace, for the duration estimate only


def estimated_minutes(program: Mapping[str, Any]) -> int:
    """Rough length of a session: work (reps × pace, or seconds) plus rests.

    Rounded up to 5 minutes; only meant for a summary line.
    """
    seconds = 0
    for exercise in exercises(program):
        reps = int(exercise["reps"]["max"])
        per_set = reps if exercise.get("load", {}).get("type") == "time" else (
            reps * SECONDS_PER_REP)
        if exercise.get("per_side"):
            per_set *= 2
        seconds += int(exercise.get("sets", 1)) * (
            per_set + rest_after(program, exercise["id"]))
    return max(5, -(-seconds // 300) * 5)


def normalize_reps(reps: Sequence[Any]) -> tuple[list[int], list[list[int]] | None]:
    """Reps per set, and per side when given as ``[left, right]`` pairs.

    A pair counts as its weaker side: that is what the progression follows.
    """
    weakest: list[int] = []
    sides: list[list[int]] = []
    paired = False
    for value in reps:
        if isinstance(value, Sequence) and not isinstance(value, str):
            pair = [int(v) for v in value]
            if not pair:
                raise ValueError("empty set")
            paired = True
            sides.append(pair)
            weakest.append(min(pair))
        else:
            sides.append([int(value), int(value)])
            weakest.append(int(value))
    return weakest, (sides if paired else None)


def find_exercise(program: Mapping[str, Any], exercise_id: str) -> dict[str, Any] | None:
    """Exercise by id."""
    return next((e for e in exercises(program) if e["id"] == exercise_id), None)


def initial_state(exercise: Mapping[str, Any], today: date) -> dict[str, Any]:
    """State of an exercise never done yet."""
    return {
        "load": exercise["load"].get("start"),
        "since": today.isoformat(),
        "history": [],
        "counted_from": 0,  # index in history where the current streak starts
        "proposal": None,
        "decisions": [],
    }


def sessions_at_current_load(state: Mapping[str, Any]) -> list[Sequence[int]]:
    """Reps per set of the sessions counted for the next proposal.

    Sessions at the current load, logged after the load was set or after the
    last refused proposal.
    """
    start = int(state.get("counted_from", 0))
    return [
        entry["reps"]
        for entry in state.get("history", [])[start:]
        if entry.get("load") == state.get("load")
    ]


def record_session(exercise: Mapping[str, Any], state: dict[str, Any], day: date,
                   reps: Sequence[int], load: Any = None) -> dict[str, Any] | None:
    """Log one exercise of a session; return the new proposal, if any.

    A load given here that differs from the current one becomes the current
    load (the user changed it by hand).
    """
    if load is not None and load != state.get("load"):
        set_load(state, day, load)
    weakest, sides = normalize_reps(reps)
    entry: dict[str, Any] = {"date": day.isoformat(), "load": state.get("load"),
                             "reps": weakest}
    if sides is not None:
        entry["sides"] = sides
    state.setdefault("history", []).append(entry)
    new = proposal(dict(exercise), state.get("load"), sessions_at_current_load(state))
    if new and new != state.get("proposal"):
        state["proposal"] = new
        return new
    return None


def decide(state: dict[str, Any], day: date, accept: bool) -> dict[str, Any] | None:
    """Accept or refuse the pending proposal. Return it, or None if none."""
    pending = state.get("proposal")
    if not pending:
        return None
    state.setdefault("decisions", []).append(
        {"date": day.isoformat(), "from": pending["from"], "to": pending["to"],
         "accepted": accept}
    )
    if accept:
        set_load(state, day, pending["to"])
    else:
        # Refused: count again from now, so it comes back later, not at once.
        state["proposal"] = None
        state["counted_from"] = len(state.get("history", []))
    return pending


def set_load(state: dict[str, Any], day: date, load: Any, since: date | None = None) -> None:
    """Set the current load by hand (migration, correction)."""
    state["load"] = load
    state["since"] = (since or day).isoformat()
    state["proposal"] = None
    state["counted_from"] = len(state.get("history", []))


def is_partial(program: Mapping[str, Any], logged: Mapping[str, Sequence[int]]) -> bool:
    """True if some planned exercise or set is missing from the session."""
    for exercise in exercises(program):
        if len(logged.get(exercise["id"], ())) < exercise["sets"]:
            return True
    return False
