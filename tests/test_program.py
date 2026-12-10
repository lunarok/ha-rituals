"""Programs: validation, sessions and proposals."""

from datetime import date, timedelta

import pytest
from engine import program as prog
from engine.program import (
    ProgramError,
    find_exercise,
    initial_state,
    record_session,
    rest_after,
    validate_program,
)

DAY = date(2026, 3, 2)
PROGRAM = {
    "name": "Full body A",
    "rest_seconds": 90,
    "blocks": [
        {"id": "A", "type": "superset", "exercises": [
            {"id": "squat", "name": "Squat", "sets": 3, "reps": {"min": 8, "max": 12},
             "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}},
            {"id": "pushup", "name": "Push-up", "sets": 2, "reps": {"min": 8, "max": 15},
             "load": {"type": "level", "levels": ["Wall", "Table", "Floor"]}},
        ]},
        {"id": "B", "exercises": [
            {"id": "plank", "sets": 2, "reps": {"min": 20, "max": 40},
             "load": {"type": "time"}},
            {"id": "lunge", "sets": 2, "reps": {"min": 8, "max": 12}},
        ]},
    ],
}


def test_validate_fills_defaults() -> None:
    program = prog.validate_program(PROGRAM)
    ex = {e["id"]: e for e in prog.exercises(program)}
    assert ex["pushup"]["load"]["start"] == "Wall"
    assert ex["plank"]["load"]["step"] == 5
    assert ex["lunge"]["load"]["type"] == "bodyweight"
    assert ex["lunge"]["name"] == "lunge"
    assert ex["squat"]["progression"] == {"rule": "double", "sessions_at_top": 2}
    assert program["blocks"][1]["type"] == "single"


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda p: p.pop("name"), "name"),
        (lambda p: p["blocks"][0]["exercises"][0].update(reps={"min": 12, "max": 8}), "reps"),
        (lambda p: p["blocks"][0]["exercises"][1].update(id="squat"), "used twice"),
        (lambda p: p["blocks"][0]["exercises"][0]["load"].update(unit="stone"), "unit"),
        (lambda p: p["blocks"][0]["exercises"][1]["load"].update(start="Bench"), "start"),
        (lambda p: p.update(blocks=[]), "blocks"),
    ],
)
def test_validate_errors(change, message) -> None:
    import copy

    data = copy.deepcopy(PROGRAM)
    change(data)
    with pytest.raises(prog.ProgramError) as err:
        prog.validate_program(data)
    assert any(message in e for e in err.value.errors)


def test_double_progression_flow() -> None:
    program = prog.validate_program(PROGRAM)
    squat = prog.find_exercise(program, "squat")
    state = prog.initial_state(squat, DAY)
    assert state["load"] == 20
    assert prog.record_session(squat, state, DAY, [12, 12, 12]) is None
    proposal = prog.record_session(squat, state, DAY + timedelta(2), [12, 13, 12])
    assert proposal == {"from": 20, "to": 22.5, "reps": 8}
    # Not proposed twice.
    assert prog.record_session(squat, state, DAY + timedelta(4), [12, 12, 12]) is None
    assert prog.decide(state, DAY + timedelta(4), accept=True) == proposal
    assert state["load"] == 22.5 and state["proposal"] is None
    assert state["since"] == (DAY + timedelta(4)).isoformat()
    assert prog.sessions_at_current_load(state) == []
    assert state["decisions"][-1]["accepted"] is True


def test_refused_proposal_comes_back_later() -> None:
    program = prog.validate_program(PROGRAM)
    pushup = prog.find_exercise(program, "pushup")
    state = prog.initial_state(pushup, DAY)
    prog.record_session(pushup, state, DAY, [15, 15])
    assert prog.record_session(pushup, state, DAY + timedelta(1), [15, 15])["to"] == "Table"
    prog.decide(state, DAY + timedelta(1), accept=False)
    assert state["load"] == "Wall"
    assert prog.record_session(pushup, state, DAY + timedelta(2), [15, 15]) is None
    assert prog.record_session(pushup, state, DAY + timedelta(3), [15, 15]) is not None


def test_manual_load_resets_count_and_partial() -> None:
    program = prog.validate_program(PROGRAM)
    squat = prog.find_exercise(program, "squat")
    state = prog.initial_state(squat, DAY)
    prog.record_session(squat, state, DAY, [12, 12, 12])
    prog.record_session(squat, state, DAY + timedelta(1), [12, 12, 12], load=25)
    assert state["load"] == 25 and len(prog.sessions_at_current_load(state)) == 1
    assert prog.is_partial(program, {"squat": [12, 12, 12]})
    assert not prog.is_partial(program, {"squat": [1, 1, 1], "pushup": [1, 1],
                                         "plank": [20, 20], "lunge": [8, 8]})


# -- rest per block / exercise, per side, fixed reps (beta.5) -----------------

SUPERSET = {
    "name": "S", "rest_seconds": 90, "blocks": [
        {"id": "A", "type": "superset", "rest_seconds": 120, "exercises": [
            {"id": "row", "reps": {"min": 8, "max": 12}},
            {"id": "pallof", "reps": {"min": 10, "max": 10}, "per_side": True},
        ]},
        {"id": "B", "exercises": [
            {"id": "plank", "reps": {"min": 30, "max": 60}, "rest_seconds": 45,
             "load": {"type": "time", "step": 5}},
            {"id": "curl", "reps": {"min": 8, "max": 12}},
        ]},
    ]}


def test_rest_priority() -> None:
    program = validate_program(SUPERSET)
    assert rest_after(program, "row") == 0  # chained to the next of the round
    assert rest_after(program, "pallof") == 120  # end of round: block rest
    assert rest_after(program, "plank") == 45  # its own
    assert rest_after(program, "curl") == 90  # program default


@pytest.mark.parametrize("bad", [
    {"rest_seconds": -1}, {"rest_seconds": "60"}, {"per_side": "yes"}])
def test_rest_and_side_validation(bad) -> None:
    data = {"name": "X", "blocks": [{"exercises": [
        {"id": "a", "reps": {"min": 8, "max": 10}, **bad}]}]}
    with pytest.raises(ProgramError):
        validate_program(data)
    with pytest.raises(ProgramError):
        validate_program({"name": "X", "blocks": [{"rest_seconds": -5, "exercises": [
            {"id": "a", "reps": {"min": 8, "max": 10}}]}]})


def test_per_side_follows_weaker_side() -> None:
    program = validate_program(SUPERSET)
    pallof = find_exercise(program, "pallof")
    assert pallof["per_side"] is True
    state = initial_state(pallof, date(2026, 3, 2))
    # Fixed reps (10 per side), 2 sessions at top needed by default.
    assert record_session(pallof, state, date(2026, 3, 2), [[10, 10], [10, 9], [10, 10]]) is None
    assert state["history"][-1]["reps"] == [10, 9, 10]
    assert state["history"][-1]["sides"] == [[10, 10], [10, 9], [10, 10]]
    assert record_session(pallof, state, date(2026, 3, 4), [[10, 10]] * 3) is None
    # One number means the same on both sides.
    new = record_session(pallof, state, date(2026, 3, 6), [10, 10, 10])
    assert new is None  # bodyweight: nothing to raise
    row = find_exercise(program, "row")
    assert row["per_side"] is False


def test_fixed_reps_raise_the_load() -> None:
    exercise = find_exercise(validate_program({"name": "X", "blocks": [{"exercises": [
        {"id": "press", "sets": 3, "reps": {"min": 12, "max": 12},
         "load": {"type": "weight", "step": 2, "start": 10},
         "progression": {"sessions_at_top": 2}}]}]}), "press")
    state = initial_state(exercise, date(2026, 3, 2))
    assert record_session(exercise, state, date(2026, 3, 2), [12, 12, 11]) is None
    assert record_session(exercise, state, date(2026, 3, 4), [12, 12, 12]) is None
    assert record_session(exercise, state, date(2026, 3, 6), [12, 12, 12]) == {
        "from": 10, "to": 12.0, "reps": 12}
