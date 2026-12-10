"""Tests for the double progression."""

from engine.progression import next_load, proposal, should_progress

SQUAT = {
    "id": "squat",
    "load": {"type": "weight", "unit": "kg", "step": 2.5},
    "sets": 3,
    "reps": {"min": 8, "max": 12},
    "progression": {"rule": "double", "sessions_at_top": 2},
}
PUSHUP = {
    "id": "pushup",
    "load": {"type": "level", "levels": ["Wall", "Table", "Floor"]},
    "sets": 2,
    "reps": {"min": 8, "max": 15},
}


def test_needs_all_sets_for_n_sessions():
    assert not should_progress(SQUAT, [[12, 12, 12]])
    assert not should_progress(SQUAT, [[12, 12, 11], [12, 12, 12]])
    assert not should_progress(SQUAT, [[12, 12], [12, 12]])  # missing a set
    assert should_progress(SQUAT, [[10, 9, 8], [12, 12, 12], [13, 12, 12]])


def test_proposal_weight_and_levels():
    assert proposal(SQUAT, 20, [[12] * 3, [12] * 3]) == {"from": 20, "to": 22.5, "reps": 8}
    assert proposal(PUSHUP, "Table", [[15, 15], [15, 16]])["to"] == "Floor"
    assert proposal(PUSHUP, "Floor", [[15, 15], [15, 15]]) is None  # top level


def test_next_load_kinds():
    assert next_load({"type": "time", "step": 10}, 30) == 40
    assert next_load({"type": "bodyweight"}, None) is None
    assert next_load({"type": "level", "levels": ["a", "b"]}, None) == "a"
