"""Workout programs, sessions and double progression through the services."""

from datetime import datetime, timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

DOMAIN = "rituals"
PROGRAM = {
    "name": "Full body A",
    "blocks": [
        {"id": "A", "type": "superset", "exercises": [
            {"id": "squat", "name": "Squat", "sets": 2, "reps": {"min": 8, "max": 12},
             "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}},
            {"id": "pushup", "name": "Push-up", "sets": 2, "reps": {"min": 8, "max": 15},
             "load": {"type": "level", "levels": ["Wall", "Table", "Floor"]}},
        ]},
    ],
}


@pytest.fixture
async def entry(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    tz = dt_util.get_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 3, 2, 18, 5, tzinfo=tz))
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]}
    )
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"}, unique_id="person.alex",
        subentries_data=[
            ConfigSubentryData(
                subentry_type="ritual", title="Workout", unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Workout", "kind": "session", "rhythm": "weekdays",
                      "weekdays": ["mon", "wed", "fri"], "times": ["18:00"],
                      "profile": "simple"},
            ),
            ConfigSubentryData(
                subentry_type="ritual", title="Vitamin", unique_id=None,
                data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Vitamin", "kind": "intake", "rhythm": "daily",
                      "times": ["08:00"], "profile": "simple"},
            ),
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def device(hass: HomeAssistant, entry: MockConfigEntry, name: str) -> str:
    return next(
        d.id for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
        if d.name == name
    )


async def call(hass: HomeAssistant, service: str, data: dict, response: bool = True):
    result = await hass.services.async_call(
        DOMAIN, service, data, blocking=True, return_response=response
    )
    await hass.async_block_till_done()
    return result


async def test_program_session_progression(hass: HomeAssistant,
                                           entry: MockConfigEntry) -> None:
    workout = device(hass, entry, "Workout")
    result = await call(hass, "import_program", {"ritual": workout, "program": PROGRAM})
    assert result == {"name": "Full body A", "exercises": ["squat", "pushup"],
                      "replaced": False}
    squat = hass.states.get("sensor.workout_squat")
    assert squat is not None and squat.state == "20"
    assert squat.attributes["unit_of_measurement"] == "kg"
    assert hass.states.get("sensor.workout_push_up").state == "Wall"

    events = async_capture_events(hass, "rituals_progression_proposed")
    session = {"ritual": workout, "exercises": [
        {"exercise": "squat", "reps": [12, 12]}, {"exercise": "pushup", "reps": [15, 10]}]}
    assert await call(hass, "log_session", session) == {"proposals": []}
    # Today's occurrence is done.
    assert hass.states.get("sensor.rituals_alex_today").state == "50.0"
    result = await call(hass, "log_session", session)
    assert result["proposals"] == [
        {"exercise": "squat", "name": "Squat", "from": 20, "to": 22.5, "reps": 8}
    ]
    assert len(events) == 1
    assert hass.states.get("sensor.workout_squat").attributes["progression_proposed"]

    assert (await call(hass, "accept_progression",
                       {"ritual": workout, "exercise": "squat"}))["to"] == 22.5
    squat = hass.states.get("sensor.workout_squat")
    assert squat.state == "22.5" and squat.attributes["sessions_at_load"] == 0
    with pytest.raises(ServiceValidationError):
        await call(hass, "accept_progression", {"ritual": workout, "exercise": "squat"})

    await call(hass, "set_load", {"ritual": workout, "exercise": "pushup", "load": "Table",
                                  "since": "2026-01-15"}, response=False)
    pushup = hass.states.get("sensor.workout_push_up")
    assert pushup.state == "Table" and pushup.attributes["since"] == "2026-01-15"
    with pytest.raises(ServiceValidationError):
        await call(hass, "set_load", {"ritual": workout, "exercise": "pushup",
                                      "load": "Ceiling"}, response=False)

    export = await call(hass, "export", {"config_entry_id": entry.entry_id})
    assert export["programs"] and len(export["exercises"]) == 1
    csv = (await call(hass, "export", {"config_entry_id": entry.entry_id,
                                       "format": "csv"}))["csv"]
    assert csv.count("\nsession,") == 4


async def test_partial_session(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    workout = device(hass, entry, "Workout")
    await call(hass, "import_program", {"ritual": workout, "program": PROGRAM})
    await call(hass, "log_session", {"ritual": workout, "exercises": [
        {"exercise": "squat", "reps": [10, 9]}]})
    records = hass.config_entries.async_get_entry(entry.entry_id).runtime_data.records
    assert [r["state"] for r in records.values()] == ["partial"]


async def test_errors(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    workout = device(hass, entry, "Workout")
    vitamin = device(hass, entry, "Vitamin")
    with pytest.raises(ServiceValidationError):
        await call(hass, "import_program", {"ritual": vitamin, "program": PROGRAM})
    with pytest.raises(ServiceValidationError):
        await call(hass, "log_session", {"ritual": workout, "exercises": [
            {"exercise": "squat", "reps": [1]}]})
    with pytest.raises(ServiceValidationError, match="name"):
        await call(hass, "import_program", {"ritual": workout, "program": {"blocks": []}})
    # JSON text is accepted too.
    import json

    result = await call(hass, "import_program",
                        {"ritual": workout, "program": json.dumps(PROGRAM)})
    assert result["exercises"] == ["squat", "pushup"]


async def test_calendar_summarizes_the_program(hass: HomeAssistant,
                                               entry: MockConfigEntry) -> None:
    workout = device(hass, entry, "Workout")
    await call(hass, "import_program", {"ritual": workout, "program": PROGRAM})
    start = dt_util.now().replace(hour=0, minute=0)
    result = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": "calendar.rituals_alex", "start_date_time": start.isoformat(),
         "end_date_time": (start + timedelta(days=1)).isoformat()},
        blocking=True, return_response=True)
    event = next(e for e in result["calendar.rituals_alex"]["events"]
                 if e["summary"] == "Workout")
    # 2 sets × (12 reps × 4 s) chained, 2 sets × (15 × 4 s + 90 s): ~10 min.
    assert event["description"] == "1 blocks, 2 exercises, about 10 min\nTo do"


async def test_level_variants(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """A harder variant brings its own rep range; the proposal restarts at its min."""
    workout = device(hass, entry, "Workout")
    program = {"name": "Push", "blocks": [{"id": "A", "exercises": [
        {"id": "pushup", "name": "Push-up", "sets": 2, "reps": {"min": 8, "max": 15},
         "progression": {"sessions_at_top": 1},
         "load": {"type": "level", "levels": [
             "Knees", {"name": "Floor", "reps": {"min": 5, "max": 10},
                       "instructions": "Chest to the floor."}]}}]}]}
    await call(hass, "import_program", {"ritual": workout, "program": program})
    pushup = hass.states.get("sensor.workout_push_up")
    assert pushup.state == "Knees" and pushup.attributes["reps_max"] == 15
    result = await call(hass, "log_session", {"ritual": workout, "exercises": [
        {"exercise": "pushup", "reps": [15, 15]}]})
    assert result["proposals"] == [
        {"exercise": "pushup", "name": "Push-up", "from": "Knees", "to": "Floor", "reps": 5}]
    await call(hass, "accept_progression", {"ritual": workout, "exercise": "pushup"})
    pushup = hass.states.get("sensor.workout_push_up")
    assert pushup.state == "Floor"
    assert (pushup.attributes["reps_min"], pushup.attributes["reps_max"]) == (5, 10)
    export = await call(hass, "export", {"config_entry_id": entry.entry_id})
    levels = next(iter(export["programs"].values()))["blocks"][0]["exercises"][0]["load"]["levels"]
    assert levels[0] == "Knees" and levels[1]["name"] == "Floor"
