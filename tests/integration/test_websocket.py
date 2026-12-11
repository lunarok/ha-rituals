"""Websocket API of the panel and the card, and their registration."""

from copy import deepcopy
from datetime import datetime
from types import MappingProxyType
from unittest.mock import patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentry, ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "rituals"
PROGRAM = {
    "name": "Full body",
    "rest_seconds": 60,
    "blocks": [{"name": "Main", "exercises": [
        {"id": "squat", "name": "Squat", "sets": 2, "reps": {"min": 8, "max": 10},
         "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20},
         "progression": {"rule": "double", "sessions_at_top": 1}},
    ]}],
}


@pytest.fixture
async def entry(hass: HomeAssistant, freezer: FrozenDateTimeFactory,
                hass_admin_user) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 3, 2, 8, 1, tzinfo=dt_util.get_time_zone("Europe/Paris")))
    assert await async_setup_component(
        hass, "person",
        {"person": [{"id": "alex", "name": "Alex", "user_id": hass_admin_user.id}]},
    )
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"},
        unique_id="person.alex", options={"snooze_minutes": 20},
        subentries_data=[
            ConfigSubentryData(
                subentry_type="ritual", title="Vitamin D", unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Vitamin D", "kind": "intake", "rhythm": "daily",
                      "times": ["08:00"], "profile": "simple", "dose": "1 drop"},
            ),
            ConfigSubentryData(
                subentry_type="ritual", title="Gym", unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Gym", "kind": "session", "rhythm": "weekly_quota",
                      "target": 2, "profile": "none"},
            ),
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def ritual_id(entry: MockConfigEntry, title: str) -> str:
    return next(s.subentry_id for s in entry.subentries.values() if s.title == title)


async def test_today_and_actions(hass: HomeAssistant, entry, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/persons"})
    persons = (await client.receive_json())["result"]
    assert persons["admin"] is True
    assert persons["persons"] == [{"entry_id": entry.entry_id, "name": "Alex",
                                   "person": "person.alex", "self": True}]

    await client.send_json_auto_id({"type": "rituals/subscribe", "entry_id": entry.entry_id})
    sub = await client.receive_json()
    assert sub["success"]

    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    today = (await client.receive_json())["result"]
    vitamin = next(i for i in today["items"] if i["name"] == "Vitamin D")
    assert vitamin["state"] == "pending"
    assert vitamin["dose"] == "1 drop"
    assert vitamin["snooze_minutes"] == 20
    gym = next(i for i in today["items"] if i["name"] == "Gym")
    assert gym["quota"] == "week" and gym["target"] == 2
    assert {r["name"]: r["kind"] for r in today["rituals"]} == {
        "Vitamin D": "intake", "Gym": "session"}

    await client.send_json_auto_id({"type": "rituals/action", "entry_id": entry.entry_id,
                                    "occurrence_id": vitamin["id"], "action": "snooze"})
    replies = [await client.receive_json(), await client.receive_json()]
    assert any(r.get("success") for r in replies)
    assert {"id": sub["id"], "type": "event", "event": {"changed": True}} in replies
    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    today = (await client.receive_json())["result"]
    snoozed = next(i for i in today["items"] if i["id"] == vitamin["id"])
    assert snoozed["state"] == "snoozed"
    assert snoozed["due"].startswith("2026-03-02T08:21")

    await client.send_json_auto_id({"type": "rituals/action", "entry_id": entry.entry_id,
                                    "occurrence_id": vitamin["id"], "action": "done"})
    await client.send_json_auto_id({"type": "rituals/week", "entry_id": entry.entry_id})
    week = await client.receive_json()
    while week.get("type") == "event" or week.get("result") == {}:  # events, done
        week = await client.receive_json()
    week = week["result"]
    assert week["days"][0] == "2026-03-02"
    assert week["rate"] == 33.3  # Vitamin D done, Gym 0 of 2


async def test_strings(hass: HomeAssistant, entry, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/strings", "language": "fr-FR"})
    texts = (await client.receive_json())["result"]
    assert texts["tab_today"] == "Aujourd'hui"
    await client.send_json_auto_id({"type": "rituals/strings", "language": "xx"})
    assert (await client.receive_json())["result"]["tab_today"] == "Today"


async def test_session_from_the_panel(hass: HomeAssistant, entry, hass_ws_client) -> None:
    gym = ritual_id(entry, "Gym")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/import_program", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "program": "{not json"})
    error = await client.receive_json()
    assert error["error"]["code"] == "invalid"

    await client.send_json_auto_id({"type": "rituals/import_program", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "program": PROGRAM})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()

    await client.send_json_auto_id({"type": "rituals/log_session", "entry_id": entry.entry_id,
                                    "ritual_id": gym,
                                    "exercises": [{"exercise": "squat", "reps": [10, 10]}]})
    result = (await client.receive_json())["result"]
    assert result["proposals"] == [{"exercise": "squat", "name": "Squat",
                                    "from": 20, "to": 22.5, "reps": 8}]
    assert result["exercises"]["squat"]["proposal"]["to"] == 22.5

    await client.send_json_auto_id({"type": "rituals/decide", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "exercise": "squat", "accept": True})
    decided = (await client.receive_json())["result"]
    assert decided["exercises"]["squat"]["load"] == 22.5

    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    today = (await client.receive_json())["result"]
    assert next(i for i in today["items"] if i["ritual_id"] == gym)["count"] == 1

    await client.send_json_auto_id({"type": "rituals/export", "entry_id": entry.entry_id})
    export = (await client.receive_json())["result"]
    assert export["programs"][gym]["name"] == "Full body"


async def test_other_users_see_nothing(hass: HomeAssistant, entry, hass_ws_client,
                                       hass_read_only_access_token) -> None:
    client = await hass_ws_client(hass, hass_read_only_access_token)
    await client.send_json_auto_id({"type": "rituals/persons"})
    result = (await client.receive_json())["result"]
    assert (result["persons"], result["admin"]) == ([], False)
    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    assert (await client.receive_json())["error"]["code"] == "forbidden"
    await client.send_json_auto_id({"type": "rituals/subscribe", "entry_id": entry.entry_id})
    assert (await client.receive_json())["error"]["code"] == "forbidden"


async def test_panel_and_card_registration(hass: HomeAssistant,
                                           freezer: FrozenDateTimeFactory,
                                           hass_client) -> None:
    hass.config.components.add("frontend")
    hass.config.language = "fr"
    with (
        patch("homeassistant.components.panel_custom.async_register_panel") as register,
        patch("homeassistant.components.frontend.add_extra_js_url") as extra,
        patch("homeassistant.components.frontend.async_remove_panel") as remove,
    ):
        assert await async_setup_component(
            hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
        entry = MockConfigEntry(domain=DOMAIN, title="Alex", data={"person": "person.alex"},
                                unique_id="person.alex")
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert register.call_count == 1
        kwargs = register.call_args.kwargs
        assert kwargs["frontend_url_path"] == "rituals"
        assert kwargs["webcomponent_name"] == "rituals-panel"
        assert kwargs["sidebar_title"] == "Rituels"
        # The version is a path segment: relative imports inherit it.
        version = hass.data["rituals_frontend"]["version"]
        assert len(version) == 12
        assert kwargs["module_url"] == f"/rituals_static/{version}/rituals-panel.js"
        assert kwargs["require_admin"] is False
        assert extra.call_args.args[1] == f"/rituals_static/{version}/rituals-card.js"

        client = await hass_client()
        common = await client.get(f"/rituals_static/{version}/rituals-common.js")
        assert common.status == 200
        assert "export function timeCell" in await common.text()
        assert "max-age" in common.headers.get("Cache-Control", "")
        legacy = await client.get("/rituals_static/rituals-card.js")  # removed in 0.12.0
        assert legacy.status == 404

        assert await hass.config_entries.async_unload(entry.entry_id)
        remove.assert_called_once_with(hass, "rituals")


async def test_validate_program(hass: HomeAssistant, entry, hass_ws_client) -> None:
    gym = ritual_id(entry, "Gym")
    client = await hass_ws_client(hass)

    async def validate(program) -> dict:
        await client.send_json_auto_id({"type": "rituals/validate_program",
                                        "entry_id": entry.entry_id, "ritual_id": gym,
                                        "program": program})
        return (await client.receive_json())["result"]

    async def stored() -> dict | None:
        await client.send_json_auto_id({"type": "rituals/session", "entry_id": entry.entry_id,
                                        "ritual_id": gym})
        return (await client.receive_json())["result"]["program"]

    # Valid, nothing to compare with yet; nothing saved.
    assert await validate(PROGRAM) == {"valid": True, "errors": [], "warnings": []}
    assert await stored() is None

    # Errors come with the path of the field and a code.
    broken = deepcopy(PROGRAM)
    broken["blocks"][0]["exercises"][0]["reps"] = {"min": 12, "max": 8}
    broken["blocks"][0]["exercises"][0]["sets"] = 0
    result = await validate(broken)
    assert not result["valid"]
    assert [(e["path"], e["code"]) for e in result["errors"]] == [
        ("blocks[0].exercises[0].sets", "sets"), ("blocks[0].exercises[0].reps", "reps")]
    result = await validate("{not json")
    assert not result["valid"] and result["errors"][0]["code"] == "json"

    # Stored program with history and a current load.
    program = deepcopy(PROGRAM)
    program["blocks"][0]["exercises"].append(
        {"id": "row", "name": "Row", "sets": 2, "reps": {"min": 8, "max": 12},
         "load": {"type": "level", "levels": ["Light", "Medium", "Heavy"],
                  "start": "Medium"}})
    program["blocks"][0]["exercises"].append(
        {"id": "plank", "name": "Plank", "sets": 2, "reps": {"min": 30, "max": 60},
         "load": {"type": "time", "step": 5}})
    await client.send_json_auto_id({"type": "rituals/import_program", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "program": program})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    await client.send_json_auto_id({"type": "rituals/log_session", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "exercises": [
                                        {"exercise": "squat", "reps": [8, 8]},
                                        {"exercise": "plank", "reps": [30, 30]}]})
    assert (await client.receive_json())["success"]

    changed = deepcopy(program)
    squat, row, plank = changed["blocks"][0]["exercises"]
    squat["load"]["start"] = 25  # current load 20 is kept
    row["load"]["levels"] = ["Light", "Heavy"]  # current level removed
    row["load"]["start"] = "Light"
    plank["id"] = "plank-hold"  # same name, new id: history does not follow
    result = await validate(changed)
    assert result["valid"]
    assert sorted((w["code"], w["exercise"]) for w in result["warnings"]) == [
        ("id_changed", "plank"), ("level_removed", "row"), ("start_changed", "squat")]
    start = next(w for w in result["warnings"] if w["code"] == "start_changed")
    assert (start["load"], start["start"], start["unit"]) == (20, 25, "kg")
    assert start["path"] == "blocks[0].exercises[0]"
    renamed = next(w for w in result["warnings"] if w["code"] == "id_changed")
    assert renamed["id"] == "plank-hold" and renamed["path"] == "blocks[0].exercises[2]"

    # An exercise with history removed; one without history removed silently.
    del changed["blocks"][0]["exercises"][1:]
    result = await validate(changed)
    assert [(w["code"], w["exercise"]) for w in result["warnings"]
            if w["code"] != "start_changed"] == [("removed", "plank")]

    # "Set load" from the editor's warning.
    await client.send_json_auto_id({"type": "rituals/set_load", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "exercise": "squat", "load": 25})
    assert (await client.receive_json())["result"]["exercises"]["squat"]["load"] == 25

    # Validation never saves.
    assert await stored() == (await stored())
    assert [e["id"] for e in (await stored())["blocks"][0]["exercises"]] == [
        "squat", "row", "plank"]
    assert (await stored())["blocks"][0]["exercises"][0]["load"]["start"] == 20


async def test_persons_gives_the_files_version(hass: HomeAssistant, entry,
                                               hass_ws_client) -> None:
    hass.data.setdefault("rituals_frontend", {})["version"] = "abc123def456"
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/persons"})
    assert (await client.receive_json())["result"]["version"] == "abc123def456"


async def test_stats(hass: HomeAssistant, entry, hass_ws_client, freezer) -> None:
    gym = ritual_id(entry, "Gym")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/import_program", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "program": PROGRAM})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    await client.send_json_auto_id({"type": "rituals/log_session", "entry_id": entry.entry_id,
                                    "ritual_id": gym,
                                    "exercises": [{"exercise": "squat", "reps": [9, 8]}]})
    assert (await client.receive_json())["success"]
    manager = hass.config_entries.async_get_entry(entry.entry_id).runtime_data
    vitamin = next(o for o in manager.today() if o.ritual_id == ritual_id(entry, "Vitamin D"))
    manager.async_complete(vitamin.id)

    await client.send_json_auto_id({"type": "rituals/stats", "entry_id": entry.entry_id,
                                    "weeks": 4})
    stats = (await client.receive_json())["result"]
    assert stats["weeks"] == ["2026-02-09", "2026-02-16", "2026-02-23", "2026-03-02"]
    by_name = {r["name"]: r for r in stats["rituals"]}
    assert by_name["Vitamin D"]["rates"][-1] == 100.0
    assert by_name["Gym"]["rates"][-1] == 50.0  # 1 of 2 this week
    (session,) = stats["sessions"]
    (squat,) = session["exercises"]
    assert (squat["type"], squat["unit"], squat["current"]) == ("weight", "kg", 20)
    assert [(p["value"], p["total"]) for p in squat["points"]] == [(20.0, 17)]


async def test_stats_every_ritual_and_days(hass: HomeAssistant, entry, hass_ws_client) -> None:
    """A ritual with nothing due yet is still listed, with its creation day;
    the day view gives one rate per day."""
    hass.config_entries.async_add_subentry(entry, ConfigSubentry(
        subentry_type="ritual", title="NSDR", unique_id=None,
        data=MappingProxyType({"created_at": "2026-03-02T08:00:00+01:00", "name": "NSDR",
                               "kind": "activity", "rhythm": "daily", "times": ["07:00"],
                               "profile": "none"})))
    await hass.async_block_till_done()
    manager = hass.config_entries.async_get_entry(entry.entry_id).runtime_data
    vitamin = next(o for o in manager.today() if o.ritual_id == ritual_id(entry, "Vitamin D"))
    manager.async_complete(vitamin.id)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/stats", "entry_id": entry.entry_id, "weeks": 4})
    stats = (await client.receive_json())["result"]
    by_name = {r["name"]: r for r in stats["rituals"]}
    assert set(by_name) == {"Vitamin D", "Gym", "NSDR"}
    assert by_name["NSDR"]["rates"] == [None] * 4
    assert by_name["NSDR"]["since"] == "2026-03-02"
    assert by_name["Vitamin D"]["since"] == "2026-01-01"

    await client.send_json_auto_id({"type": "rituals/stats", "entry_id": entry.entry_id,
                                    "granularity": "day", "days": 30})
    stats = (await client.receive_json())["result"]
    assert stats["granularity"] == "day" and len(stats["periods"]) == 30
    assert stats["periods"][-1] == "2026-03-02"
    # Today: vitamin done, Gym's weekly quota proposed and not done yet.
    assert stats["overall"][-1] == 50.0
    # Yesterday (a Sunday): vitamin missed; last week's quota already counted its days.
    assert stats["overall"][-2] is not None
    assert len({r["name"] for r in stats["rituals"]}) == 3


async def test_tomorrow_and_session_intro(hass: HomeAssistant, entry, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id, "offset": 1})
    tomorrow = (await client.receive_json())["result"]
    assert tomorrow["date"] == "2026-03-03" and tomorrow["rate"] is None
    assert [i["name"] for i in tomorrow["items"] if i["timed"]] == ["Vitamin D"]
    assert all(i["state"] == "pending" for i in tomorrow["items"])

    gym = ritual_id(entry, "Gym")
    program = {**PROGRAM, "notes": "Breathe out on effort.",
               "blocks": [{**PROGRAM["blocks"][0], "note": "Alternate A1 and A2."}]}
    await client.send_json_auto_id({"type": "rituals/import_program", "entry_id": entry.entry_id,
                                    "ritual_id": gym, "program": program})
    assert (await client.receive_json())["success"]
    await client.send_json_auto_id({"type": "rituals/session", "entry_id": entry.entry_id,
                                    "ritual_id": gym})
    session = (await client.receive_json())["result"]
    assert session["program"]["notes"] == "Breathe out on effort."
    assert session["program"]["blocks"][0]["note"] == "Alternate A1 and A2."
    assert session["minutes"] >= 5
    assert [(s["exercise"], s["set"]) for s in session["plan"]] == [("squat", 1), ("squat", 2)]
    assert session["plan_by_exercise"] == session["plan"]
    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    rituals = {r["name"]: r for r in (await client.receive_json())["result"]["rituals"]}
    assert rituals["Gym"]["notes"] == "Breathe out on effort."
    assert rituals["Gym"]["loads"][0] == {
        "id": "squat", "name": "Squat", "type": "weight", "unit": "kg", "load": 20,
        "at_top": 0, "needed": 1, "proposal": False}
    assert "loads" not in rituals["Vitamin D"]
