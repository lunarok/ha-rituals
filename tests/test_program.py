"""Programs: validation, sessions and proposals."""

from datetime import date, timedelta

import pytest
from engine import program as prog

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
