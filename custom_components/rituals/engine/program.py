"""Workout programs (JSON) and the state of each exercise.

A program is a plain JSON document::

    {"name": "Full body A", "rest_seconds": 90, "blocks": [
        {"id": "A", "type": "superset", "exercises": [
            {"id": "squat", "name": "Squat", "sets": 4,
             "reps": {"min": 8, "max": 15},
             "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20},
             "progression": {"rule": "double", "sessions_at_top": 2},
             "instructions": "...", "media": "https://..."}]}]}

Load types: ``weight`` (unit, step), ``level`` (ordered ``levels``: names,
or variants ``{"name", "reps", "instructions", "media"}``, see ``levels.py``),
``bodyweight`` (no load), ``time`` (seconds per set, step). ``start`` is the
initial load (first level by default). For ``time``, reps are seconds.

Fixed reps (``"reps": {"min": 12, "max": 12}``) are allowed: the load goes
up after ``sessions_at_top`` sessions at 12 on every set.

Optional:

- ``notes`` on the program and ``note`` on a block (Markdown): general rules
  shown on the guided session's intro screen, and a block's note above its
  first exercise (e.g. "superset: alternate A1 and A2, rest after A2").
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
from typing import Any, Self

from .levels import VARIANT_FIELDS, effective, level_names
from .progression import at_top, proposal

LOAD_TYPES = ("weight", "level", "bodyweight", "time")
BLOCK_TYPES = ("single", "superset", "circuit")
WEIGHT_UNITS = ("kg", "lb")


class Issue(str):
    """One problem: ``"path: message"``, with ``path`` and ``code`` attached.

    A ``str`` so that existing callers keep joining the messages; the panel
    uses ``path`` to show it under the field and ``code`` to translate it.
    """

    path: str
    code: str
    message: str

    def __new__(cls, path: str, code: str, message: str) -> Self:
        """Build ``path: message``."""
        issue = super().__new__(cls, f"{path}: {message}" if path else message)
        issue.path, issue.code, issue.message = path, code, message
        return issue

    def as_dict(self) -> dict[str, str]:
        """For the websocket API."""
        return {"path": self.path, "code": self.code, "message": self.message}


class ProgramError(ValueError):
    """Invalid program; ``errors`` lists every problem found (``Issue``)."""

    def __init__(self, errors: list[Issue]) -> None:
        """Initialize."""
        super().__init__("; ".join(errors))
        self.errors = errors


def _int(value: Any, minimum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def _number(value: Any) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def validate_program(data: Any) -> dict[str, Any]:
    """Check a program and return it normalized (defaults filled in)."""
    errors: list[Issue] = []
    if not isinstance(data, Mapping):
        raise ProgramError([Issue("", "object", "the program must be a JSON object")])
    program: dict[str, Any] = {
        "name": data.get("name"),
        "rest_seconds": data.get("rest_seconds", 90),
        "blocks": [],
    }
    if not isinstance(program["name"], str) or not program["name"].strip():
        errors.append(Issue("name", "required", "required text"))
    if not _int(program["rest_seconds"], 0):
        errors.append(Issue("rest_seconds", "seconds", "whole number of seconds ≥ 0"))
    _optional_text(data, program, "notes", "notes", errors)
    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errors.append(Issue("blocks", "no_block", "at least one block"))
        blocks = []
    seen: set[str] = set()
    for b_index, block in enumerate(blocks):
        where = f"blocks[{b_index}]"
        if not isinstance(block, Mapping):
            errors.append(Issue(f"{where}", "object", "object expected"))
            continue
        out_block = {
            "id": str(block.get("id", b_index + 1)),
            "type": block.get("type", "single"),
            "exercises": [],
        }
        _optional_text(block, out_block, "note", f"{where}.note", errors)
        if "rest_seconds" in block:
            out_block["rest_seconds"] = block["rest_seconds"]
            if not _int(block["rest_seconds"], 0):
                errors.append(Issue(f"{where}.rest_seconds", "seconds", "whole number of seconds ≥ 0"))
        if out_block["type"] not in BLOCK_TYPES:
            errors.append(Issue(f"{where}.type", "block_type", f"one of {', '.join(BLOCK_TYPES)}"))
        exercises = block.get("exercises")
        if not isinstance(exercises, list) or not exercises:
            errors.append(Issue(f"{where}.exercises", "no_exercise", "at least one exercise"))
            exercises = []
        for e_index, exercise in enumerate(exercises):
            out = _validate_exercise(exercise, f"{where}.exercises[{e_index}]", errors)
            if out is None:
                continue
            if out["id"] in seen:
                errors.append(Issue(f"{where}.exercises[{e_index}].id", "duplicate_id", f"'{out['id']}' used twice"))
            seen.add(out["id"])
            out_block["exercises"].append(out)
        program["blocks"].append(out_block)
    if errors:
        raise ProgramError(errors)
    return program


def _optional_text(source: Mapping[str, Any], out: dict[str, Any], key: str,
                   path: str, errors: list[Issue]) -> None:
    """Copy an optional Markdown text; blank counts as absent."""
    value = source.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        return
    if not isinstance(value, str):
        errors.append(Issue(path, "text", "text"))
        return
    out[key] = value


def _validate_exercise(exercise: Any, where: str, errors: list[Issue]) -> dict[str, Any] | None:
    if not isinstance(exercise, Mapping):
        errors.append(Issue(f"{where}", "object", "object expected"))
        return None
    out = dict(exercise)
    ex_id = exercise.get("id")
    if not isinstance(ex_id, str) or not ex_id.strip() or "|" in ex_id:
        errors.append(Issue(f"{where}.id", "id", "required text (without '|')"))
    if not isinstance(exercise.get("name", ex_id), str):
        errors.append(Issue(f"{where}.name", "text", "text"))
    out.setdefault("name", ex_id)
    out.setdefault("sets", 3)
    if not _int(out["sets"], 1):
        errors.append(Issue(f"{where}.sets", "sets", "whole number ≥ 1"))
    if not _valid_reps(exercise.get("reps")):
        errors.append(Issue(f"{where}.reps", "reps", "{\"min\": n, \"max\": m} with 1 ≤ n ≤ m"))
    load = dict(exercise.get("load") or {"type": "bodyweight"})
    kind = load.get("type")
    if kind not in LOAD_TYPES:
        errors.append(Issue(f"{where}.load.type", "load_type", f"one of {', '.join(LOAD_TYPES)}"))
    elif kind == "weight":
        load.setdefault("unit", "kg")
        if load["unit"] not in WEIGHT_UNITS:
            errors.append(Issue(f"{where}.load.unit", "unit", "kg or lb"))
        if not _number(load.get("step")) or load["step"] <= 0:
            errors.append(Issue(f"{where}.load.step", "step", "positive number"))
        load.setdefault("start", 0)
        if not _number(load["start"]) or load["start"] < 0:
            errors.append(Issue(f"{where}.load.start", "start", "number ≥ 0"))
    elif kind == "level":
        levels = load.get("levels")
        if not isinstance(levels, list) or not levels:
            errors.append(Issue(f"{where}.load.levels", "levels", "list of distinct names"))
        else:
            for l_index, level in enumerate(levels):
                _validate_level(level, f"{where}.load.levels[{l_index}]", errors)
            names = level_names(load)
            valid = all(isinstance(n, str) and n for n in names)
            if valid and len(set(names)) != len(names):
                errors.append(Issue(f"{where}.load.levels", "levels", "list of distinct names"))
            elif valid:
                load.setdefault("start", names[0])
                if load["start"] not in names:
                    errors.append(Issue(f"{where}.load.start", "start_level", "one of the levels"))
    elif kind == "time":
        load.setdefault("step", 5)
        if not _int(load["step"], 1):
            errors.append(Issue(f"{where}.load.step", "time_step", "whole number of seconds ≥ 1"))
        load.setdefault("start", None)
    out["load"] = load
    rule = dict(exercise.get("progression") or {})
    rule.setdefault("rule", "double")
    rule.setdefault("sessions_at_top", 2)
    if rule["rule"] not in ("double", "none") or not _int(rule["sessions_at_top"], 1):
        errors.append(Issue(f"{where}.progression", "progression", "rule double|none, sessions_at_top ≥ 1"))
    out["progression"] = rule
    if "rest_seconds" in exercise and not _int(exercise["rest_seconds"], 0):
        errors.append(Issue(f"{where}.rest_seconds", "seconds", "whole number of seconds ≥ 0"))
    if not isinstance(exercise.get("per_side", False), bool):
        errors.append(Issue(f"{where}.per_side", "per_side", "true or false"))
    out["per_side"] = bool(exercise.get("per_side", False))
    return out


def _valid_reps(reps: Any) -> bool:
    return (isinstance(reps, Mapping) and _int(reps.get("min"), 1)
            and _int(reps.get("max"), 1) and reps["min"] <= reps["max"])


def _validate_level(level: Any, where: str, errors: list[Issue]) -> None:
    """A level: a non-empty name, or a variant object (see ``levels.py``)."""
    if isinstance(level, str):
        if not level:
            errors.append(Issue(where, "level_name", "required text"))
        return
    if not isinstance(level, Mapping):
        errors.append(Issue(where, "level", "name or {\"name\": ...} object"))
        return
    if not isinstance(level.get("name"), str) or not level["name"]:
        errors.append(Issue(f"{where}.name", "level_name", "required text"))
    if "reps" in level and not _valid_reps(level["reps"]):
        errors.append(Issue(f"{where}.reps", "reps", "{\"min\": n, \"max\": m} with 1 ≤ n ≤ m"))
    for key in ("instructions", "media"):
        if key in level and not isinstance(level[key], str):
            errors.append(Issue(f"{where}.{key}", "text", "text"))
    unknown = sorted(set(level) - {"name", *VARIANT_FIELDS})
    if unknown:
        errors.append(Issue(where, "level_keys", f"unknown keys: {', '.join(unknown)}"))


def exercise_paths(program: Mapping[str, Any]) -> dict[str, str]:
    """``exercise id → "blocks[i].exercises[j]"``."""
    return {
        exercise["id"]: f"blocks[{b}].exercises[{e}]"
        for b, block in enumerate(program.get("blocks", []))
        for e, exercise in enumerate(block.get("exercises", []))
    }


def change_warnings(old: Mapping[str, Any] | None, new: Mapping[str, Any],
                    states: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """What replacing ``old`` by ``new`` does to the exercises' history and loads.

    Nothing is lost (states are kept by exercise id), but some of it stops
    showing or no longer matches the program:

    - ``removed``: an exercise with history is gone (history kept, not shown);
    - ``id_changed``: same name, new id: a new exercise, the history stays
      with the old id;
    - ``start_changed``: ``load.start`` changed but the exercise already has a
      current load, which is kept (use *Set load* to change it);
    - ``level_removed``: the current level is no longer in the levels.
    """
    warnings: list[dict[str, Any]] = []
    old_exercises = {e["id"]: e for e in exercises(old or {})}
    new_exercises = {e["id"]: e for e in exercises(new)}
    paths = exercise_paths(new)
    new_by_name = {e.get("name"): e for e in new_exercises.values()}
    for ex_id, exercise in old_exercises.items():
        state = states.get(ex_id) or {}
        if ex_id in new_exercises or not state.get("history"):
            continue
        twin = new_by_name.get(exercise.get("name"))
        if twin is not None and twin["id"] not in old_exercises:
            warnings.append({"code": "id_changed", "exercise": ex_id, "id": twin["id"],
                             "name": exercise.get("name") or ex_id,
                             "path": paths[twin["id"]]})
        else:
            warnings.append({"code": "removed", "exercise": ex_id,
                             "name": exercise.get("name") or ex_id, "path": ""})
    for ex_id, exercise in new_exercises.items():
        state = states.get(ex_id)
        before = old_exercises.get(ex_id)
        if not state or before is None:
            continue
        load = exercise.get("load", {})
        current = state.get("load")
        base = {"exercise": ex_id, "name": exercise.get("name") or ex_id,
                "path": paths[ex_id], "load": current}
        if load.get("type") == "level" and current is not None \
                and current not in level_names(load):
            warnings.append({"code": "level_removed", **base})
        elif (current is not None and load.get("type") in ("weight", "level", "time")
              and load.get("start") != before.get("load", {}).get("start")
              and current != load.get("start")):
            warnings.append({"code": "start_changed", **base, "start": load.get("start"),
                             "unit": load.get("unit", "")})
    return warnings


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


def current_exercise(exercise: Mapping[str, Any], state: Mapping[str, Any] | None) -> dict[str, Any]:
    """The exercise with the details of its current level (variants)."""
    return effective(exercise, (state or {}).get("load"))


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


def top_streak(exercise: Mapping[str, Any], state: Mapping[str, Any]) -> int:
    """Latest sessions in a row at the top of the range, at the current load."""
    current = current_exercise(exercise, state)
    count = 0
    for reps in reversed(sessions_at_current_load(state)):
        if not at_top(current, reps):
            break
        count += 1
    return count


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
