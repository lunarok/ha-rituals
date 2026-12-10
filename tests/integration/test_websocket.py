"""Websocket API of the panel and the card, and their registration."""

from datetime import datetime
from unittest.mock import patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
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
    assert (await client.receive_json())["result"] == {"persons": [], "admin": False}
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
        legacy = await client.get("/rituals_static/rituals-card.js")  # deprecated path
        assert legacy.status == 200
        assert "max-age" not in legacy.headers.get("Cache-Control", "")

        assert await hass.config_entries.async_unload(entry.entry_id)
        remove.assert_called_once_with(hass, "rituals")
