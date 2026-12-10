"""Tests for level variants (a level with its own reps, instructions, media)."""

from datetime import date

import pytest
from engine import program as prog
from engine.levels import effective, level_names
from engine.progression import proposal
from engine.stats import load_series

PUSHUPS = {
    "id": "pushups", "name": "Push-ups", "sets": 2,
    "reps": {"min": 8, "max": 15}, "instructions": "Keep the body straight.",
    "load": {"type": "level", "levels": [
        "Knee push-ups",
        {"name": "Push-ups", "reps": {"min": 5, "max": 10},
         "instructions": "Chest to the floor.", "media": "https://example.org/p"},
    ]},
}


def _program(exercise):
    return {"name": "P", "blocks": [{"id": "A", "exercises": [exercise]}]}


def test_mixed_levels_validate_and_keep_their_form() -> None:
    program = prog.validate_program(_program(PUSHUPS))
    load = program["blocks"][0]["exercises"][0]["load"]
    assert load["start"] == "Knee push-ups"
    assert load["levels"][1]["reps"] == {"min": 5, "max": 10}
    assert level_names(load) == ["Knee push-ups", "Push-ups"]


@pytest.mark.parametrize(("levels", "path"), [
    (["A", {"name": "A"}], "load.levels"),
    ([{"reps": {"min": 1, "max": 2}}], "load.levels[0].name"),
    ([{"name": "A", "reps": {"min": 5, "max": 2}}], "load.levels[0].reps"),
    ([{"name": "A", "media": 3}], "load.levels[0].media"),
    ([{"name": "A", "sets": 3}], "load.levels[0]"),
    ([""], "load.levels[0]"),
    ([3], "load.levels[0]"),
])
def test_invalid_levels(levels, path) -> None:
    exercise = {**PUSHUPS, "load": {"type": "level", "levels": levels}}
    with pytest.raises(prog.ProgramError) as err:
        prog.validate_program(_program(exercise))
    assert any(issue.path == f"blocks[0].exercises[0].{path}" for issue in err.value.errors)


def test_effective_takes_the_variant_details() -> None:
    knees = effective(PUSHUPS, "Knee push-ups")
    assert knees["reps"] == {"min": 8, "max": 15}
    assert knees["instructions"] == "Keep the body straight."
    full = effective(PUSHUPS, "Push-ups")
    assert full["reps"] == {"min": 5, "max": 10}
    assert full["instructions"] == "Chest to the floor."
    assert full["media"] == "https://example.org/p"
    assert effective(PUSHUPS, None)["reps"]["max"] == 15  # start level


def test_progression_uses_the_level_range() -> None:
    # Knees: top is 15, then restart at 5 (the next level's min).
    assert proposal(PUSHUPS, "Knee push-ups", [[15, 15], [15, 15]]) == {
        "from": "Knee push-ups", "to": "Push-ups", "reps": 5}
    assert proposal(PUSHUPS, "Knee push-ups", [[10, 10], [10, 10]]) is None
    # Last level: no next one even at its own top (10).
    assert proposal(PUSHUPS, "Push-ups", [[10, 10], [10, 10]]) is None


def test_record_session_at_a_variant() -> None:
    exercise = prog.validate_program(_program(PUSHUPS))["blocks"][0]["exercises"][0]
    state = prog.initial_state(exercise, date(2026, 12, 1))
    prog.set_load(state, date(2026, 12, 1), "Push-ups")
    assert prog.current_exercise(exercise, state)["reps"]["max"] == 10
    prog.record_session(exercise, state, date(2026, 12, 2), [10, 10])
    assert prog.record_session(exercise, state, date(2026, 12, 4), [10, 10]) is None
    series = load_series(exercise, state, date(2026, 12, 1))
    assert [p["value"] for p in series] == [1.0, 1.0]


def test_level_removed_warning_with_variants() -> None:
    old = prog.validate_program(_program(PUSHUPS))
    new = prog.validate_program(_program({**PUSHUPS, "load": {"type": "level", "levels": ["Knee push-ups"]}}))
    warnings = prog.change_warnings(old, new, {"pushups": {"load": "Push-ups", "history": []}})
    assert [w["code"] for w in warnings] == ["level_removed"]
