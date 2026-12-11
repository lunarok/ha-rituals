"""Plan of a guided session: rounds for supersets and circuits."""

from engine.program import validate_program
from engine.session import build_plan


def ex(id_, sets=3, **kw):
    return {"id": id_, "sets": sets, "reps": {"min": 8, "max": 12}, **kw}


def program(*blocks, rest=90):
    return validate_program({"name": "P", "rest_seconds": rest, "blocks": list(blocks)})


def short(plan):
    return [(s["exercise"], s["set"], s["rest_after"]) for s in plan]


def test_superset_three_by_three() -> None:
    plan = build_plan(program({"id": "A", "type": "superset", "rest_seconds": 120,
                               "exercises": [ex("a1"), ex("a2")]},
                              {"id": "B", "exercises": [ex("b1", 1)]}))
    assert short(plan)[:6] == [("a1", 1, 0), ("a2", 1, 120), ("a1", 2, 0), ("a2", 2, 120),
                               ("a1", 3, 0), ("a2", 3, 120)]
    assert [(s["round"], s["rounds"], s["label"]) for s in plan[:2]] == [(1, 3, "A1"), (1, 3, "A2")]
    assert plan[-1]["rest_after"] == 0  # nothing after the last step
    assert [s["first_in_block"] for s in plan] == [True] + [False] * 5 + [True]


def test_uneven_sets_last_round_has_only_the_longer_one() -> None:
    plan = build_plan(program({"id": "A", "type": "circuit", "exercises": [ex("a1", 4), ex("a2", 3)]},
                              {"id": "B", "exercises": [ex("b1", 1)]}))
    block = [s for s in plan if s["block"] == "A"]
    assert len(block) == 7
    assert short(block)[-1] == ("a1", 4, 90)  # alone in round 4, rests before B
    assert {s["rounds"] for s in block} == {4}


def test_single_block_rests_between_sets() -> None:
    plan = build_plan(program({"id": "A", "exercises": [ex("a1", 3, rest_seconds=60)]},
                              {"id": "B", "exercises": [ex("b1", 2)]}))
    assert short(plan) == [("a1", 1, 60), ("a1", 2, 60), ("a1", 3, 60), ("b1", 1, 90), ("b1", 2, 0)]


def test_rest_priorities() -> None:
    # Exercise > block > program; an exercise's own rest is a wanted transition inside a round.
    plan = build_plan(program(
        {"id": "A", "type": "superset", "rest_seconds": 45,
         "exercises": [ex("a1", 2, rest_seconds=15), ex("a2", 2)]},
        {"id": "B", "type": "superset", "exercises": [ex("b1", 1), ex("b2", 1)]},
        {"id": "C", "exercises": [ex("c1", 1)]}, rest=100))
    assert short(plan) == [("a1", 1, 15), ("a2", 1, 45), ("a1", 2, 15), ("a2", 2, 45),
                           ("b1", 1, 0), ("b2", 1, 100), ("c1", 1, 0)]


def test_per_side_and_time_are_one_step_per_set() -> None:
    plan = build_plan(program({"id": "A", "type": "superset", "exercises": [
        ex("lunge", 2, per_side=True), ex("plank", 2, load={"type": "time", "step": 5})]}))
    assert [(s["exercise"], s["per_side"], s["timed"]) for s in plan] == [
        ("lunge", True, False), ("plank", False, True)] * 2


def test_without_multi_exercise_blocks_the_modes_agree() -> None:
    p = program({"id": "A", "exercises": [ex("a1", 2), ex("a2", 2)]},
                {"id": "B", "type": "superset", "exercises": [ex("b1", 2)]})
    assert build_plan(p, "rounds") == build_plan(p, "exercise")


def test_exercise_mode_keeps_the_old_order() -> None:
    p = program({"id": "A", "type": "superset", "rest_seconds": 120,
                 "exercises": [ex("a1", 2), ex("a2", 2)]},
                {"id": "B", "exercises": [ex("b1", 1)]})
    assert short(build_plan(p, "exercise")) == [
        ("a1", 1, 0), ("a1", 2, 0), ("a2", 1, 120), ("a2", 2, 120), ("b1", 1, 0)]
