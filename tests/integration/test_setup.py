"""Set up a person with rituals and drive the to-do list."""

from datetime import datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "rituals"


@pytest.fixture
async def entry(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 3, 2, 8, 1, tzinfo=dt_util.get_time_zone("Europe/Paris")))
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]}
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Alex",
        data={"person": "person.alex"},
        unique_id="person.alex",
        subentries_data=[
            ConfigSubentryData(
                subentry_type="ritual",
                title="Vitamin D",
                unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Vitamin D", "kind": "intake", "rhythm": "daily",
                      "times": ["08:00"], "profile": "simple", "dose": "1 drop"},
            ),
            ConfigSubentryData(
                subentry_type="ritual",
                title="Walk",
                unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Walk", "kind": "activity", "rhythm": "weekly_quota",
                      "target": 3, "hint_time": "17:00:00", "profile": "simple"},
            ),
            ConfigSubentryData(
                subentry_type="ritual",
                title="Breathe",
                unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Breathe", "kind": "activity", "rhythm": "daily",
                      "times": ["08:00"], "profile": "simple", "track": False},
            ),
            ConfigSubentryData(
                subentry_type="ritual",
                title="Handgrip",
                unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Handgrip", "kind": "activity", "rhythm": "daily_quota",
                      "target": 2, "times": [], "profile": "none"},
            ),
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_entities_and_todo(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    todo = hass.states.get("todo.rituals_alex")
    # Breathe is a pure reminder: not in the list.
    assert todo is not None and todo.state == "3"
    assert hass.states.get("sensor.rituals_alex_today").state == "0.0"
    assert hass.states.get("calendar.rituals_alex") is not None

    items = await hass.services.async_call(
        "todo", "get_items", {"entity_id": "todo.rituals_alex"},
        blocking=True, return_response=True,
    )
    items = items["todo.rituals_alex"]["items"]
    vitamin = next(i for i in items if i["summary"].startswith("Vitamin D"))
    await hass.services.async_call(
        "todo", "update_item",
        {"entity_id": "todo.rituals_alex", "item": vitamin["uid"], "status": "completed"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert hass.states.get("todo.rituals_alex").state == "2"
    # Vitamin 1/1, Walk 0/1 today, Handgrip 0/2.
    assert hass.states.get("sensor.rituals_alex_today").state == "25.0"

    # Weekly quota through the service, targeting the person.
    await hass.services.async_call(
        DOMAIN, "complete", {"occurrence_id": next(
            i["uid"] for i in items if i["summary"].startswith("Walk"))},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert hass.states.get("todo.rituals_alex").state == "1"
    week = hass.states.get("sensor.rituals_alex_week")
    assert week.attributes["quotas"] == {"Walk": "1/3"}


async def test_pause_switch(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    switches = [s.entity_id for s in hass.states.async_all("switch")]
    assert len(switches) == 4
    vitamin_switch = next(s for s in switches if "vitamin" in s)
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": vitamin_switch}, blocking=True
    )
    await hass.async_block_till_done()
    assert hass.states.get("todo.rituals_alex").state == "2"


async def test_unload(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_unload(entry.entry_id)
