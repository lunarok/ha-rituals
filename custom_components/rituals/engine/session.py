"""Plan of a guided session: the ordered steps (one set of one exercise each).

Two modes:

- ``rounds`` (default): a ``superset`` or ``circuit`` block is done round by
  round: A1 set 1, A2 set 1, rest, A1 set 2, A2 set 2, rest… A block has as
  many rounds as its exercise with the most sets; an exercise with fewer sets
  drops out of the last rounds. A ``single`` block is done exercise by
  exercise, all sets in a row.
- ``exercise``: every block exercise by exercise (the order before 0.17).

The rest after a step follows :func:`program.rest_after`: the exercise's own
rest, else, after the last exercise of a round (or any set of a ``single``
block), the block's, else the program's; inside a round the exercises are
chained without rest unless they set their own. Nothing comes after the last
step of the session.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .program import rest_after

MODES = ("rounds", "exercise")
MULTI = ("superset", "circuit")


def _step(block: Mapping[str, Any], index: int, exercise: Mapping[str, Any],
          round_: int, rounds: int, set_: int, rest: int) -> dict[str, Any]:
    return {
        "block": block["id"],
        "label": f"{block['id']}{index + 1}",
        "round": round_,
        "rounds": rounds,
        "exercise": exercise["id"],
        "set": set_,
        "sets": int(exercise["sets"]),
        "rest_after": rest,
        "timed": exercise.get("load", {}).get("type") == "time",
        "per_side": bool(exercise.get("per_side")),
    }


def build_plan(program: Mapping[str, Any], mode: str = "rounds") -> list[dict[str, Any]]:
    """The steps of a session (``set`` and ``round`` count from 1)."""
    steps: list[dict[str, Any]] = []
    for block in program.get("blocks", []):
        exercises = list(block.get("exercises", []))
        if not exercises:
            continue
        by_rounds = mode == "rounds" and block.get("type", "single") in MULTI
        if by_rounds:
            rounds = max(int(e["sets"]) for e in exercises)
            for round_ in range(1, rounds + 1):
                for index, exercise in enumerate(exercises):
                    if int(exercise["sets"]) >= round_:
                        steps.append(_step(block, index, exercise, round_, rounds, round_,
                                           rest_after(program, exercise["id"])))
            # The last exercise present in a short last round ends the round.
            _end_rounds_with_block_rest(program, block, steps)
        else:
            for index, exercise in enumerate(exercises):
                sets = int(exercise["sets"])
                for set_ in range(1, sets + 1):
                    steps.append(_step(block, index, exercise, set_, sets, set_,
                                       rest_after(program, exercise["id"])))
    if steps:
        steps[-1]["rest_after"] = 0
    for position, step in enumerate(steps):
        step["first_in_block"] = position == 0 or steps[position - 1]["block"] != step["block"]
    return steps


def _end_rounds_with_block_rest(program: Mapping[str, Any], block: Mapping[str, Any],
                                steps: list[dict[str, Any]]) -> None:
    """The last step of each round rests for the block's rest (also in a short
    round where the block's last exercise has no set left), unless its
    exercise sets its own rest."""
    own = {e["id"] for e in block["exercises"] if "rest_seconds" in e}
    rest = int(block.get("rest_seconds", program.get("rest_seconds", 90)))
    tails: dict[int, dict[str, Any]] = {}
    for step in steps:
        if step["block"] == block["id"]:
            tails[step["round"]] = step
    for tail in tails.values():
        if tail["exercise"] not in own:
            tail["rest_after"] = rest
