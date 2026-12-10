"""Creation date, pauses, anchors, devices and the weekly report."""

from datetime import datetime, timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

DOMAIN = "rituals"


def paris(day: int, h: int, m: int = 0) -> datetime:
    """March 2026: Monday 2 to Sunday 8."""
    return datetime(2026, 3, day, h, m, tzinfo=dt_util.get_time_zone("Europe/Paris"))


def sub(name: str, created: datetime | None, **data) -> ConfigSubentryData:
    base = {"name": name, "kind": "intake", "rhythm": "daily", "profile": "simple", **data}
    if created is not None:
        base["created_at"] = created.isoformat()
    return ConfigSubentryData(subentry_type="ritual", title=name, unique_id=None, data=base)


async def start(hass: HomeAssistant, freezer: FrozenDateTimeFactory, now: datetime,
                subentries: list, stored: dict | None = None, hass_storage=None,
                options: dict | None = None) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(now)
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(domain=DOMAIN, title="Alex", data={"person": "person.alex"},
                            unique_id="person.alex", entry_id="alexentry",
                            options=options or {}, subentries_data=subentries)
    if stored is not None:
        hass_storage["rituals.alexentry"] = {"version": 1, "key": "rituals.alexentry",
                                             "data": stored}
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def rid(entry: MockConfigEntry, name: str) -> str:
    return next(s.subentry_id for s in entry.subentries.values() if s.title == name)


async def test_created_mid_afternoon(hass: HomeAssistant, freezer) -> None:
    calls = async_mock_service(hass, "notify", "mobile_app_alex")
    entry = await start(hass, freezer, paris(5, 15, 10), [
        sub("Three", paris(5, 15, 6), times=["08:00", "12:00", "19:00"]),
        sub("Quota", paris(5, 15, 6), kind="activity", rhythm="weekly_quota",
            target=3, hint_time="17:00:00"),
    ], options={"notify_service": "notify.mobile_app_alex"})
    today = hass.states.get("sensor.rituals_alex_today")
    assert today.attributes["total"] == 2  # 19:00 and the quota
    week = hass.states.get("sensor.rituals_alex_week")
    assert week.attributes["missed"] == 0
    assert week.attributes["quotas"] == {"Quota": "0/2"}  # Thursday to Sunday
    assert calls == []  # no catch-up for 8:00 and 12:00
    await hass.async_block_till_done()
    freezer.move_to(paris(5, 19))
    async_fire_time_changed(hass, paris(5, 19))
    await hass.async_block_till_done()
    # 19:00 and the quota's 17:00 hint: nothing from before the creation.
    assert [c.data["message"] for c in calls] == ["• Three\n• Quota (0/2 this week)"]
    assert entry.state.value == "loaded"


async def test_migration_keeps_history(hass: HomeAssistant, freezer, hass_storage) -> None:
    """A ritual from before created_at starts at its earliest completion."""
    stored = {"records": {}, "enabled": {}}
    subentry = sub("Daily", None, times=["08:00"])
    entry = await start(hass, freezer, paris(5, 9), [subentry], stored, hass_storage)
    ritual = rid(entry, "Daily")
    manager = entry.runtime_data
    # No record: starts now, nothing missed before.
    assert manager.start_of(ritual) == paris(5, 9)
    assert hass.states.get("sensor.rituals_alex_week").attributes["missed"] == 0
    # The start is stored: a restart the next day keeps it.
    await hass.config_entries.async_unload(entry.entry_id)
    assert hass_storage["rituals.alexentry"]["data"]["started"][ritual] == (
        paris(5, 9).isoformat())
    freezer.move_to(paris(6, 9))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.start_of(ritual) == paris(5, 9)


async def test_migration_from_records(hass: HomeAssistant, freezer, hass_storage) -> None:
    subentry = sub("Daily", None, times=["08:00"])
    # The subentry id is random: set up once to learn it, then restart with a
    # stored completion as an older version would have left it.
    entry = await start(hass, freezer, paris(5, 9), [subentry], {"records": {}},
                        hass_storage)
    ritual = rid(entry, "Daily")
    await hass.config_entries.async_unload(entry.entry_id)
    hass_storage["rituals.alexentry"] = {"version": 1, "key": "rituals.alexentry", "data": {
        "records": {f"{ritual}:2026-03-03T0800": {"state": "done",
                                                  "done_at": paris(3, 8, 5).isoformat()}},
        "enabled": {}}}
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.start_of(ritual) == paris(3, 8, 5)
    week = hass.states.get("sensor.rituals_alex_week")
    # Monday's 8:00 did not exist; Tuesday's 8:00 was before 8:05 either:
    # only Wednesday counts as missed.
    assert week.attributes["missed"] == 1


async def test_pause_is_not_missed(hass: HomeAssistant, freezer) -> None:
    entry = await start(hass, freezer, paris(2, 9), [
        sub("Daily", paris(1, 0), times=["08:00"])])
    switch = "switch.daily_active"
    await hass.services.async_call("switch", "turn_off", {"entity_id": switch}, blocking=True)
    freezer.move_to(paris(5, 7))
    await hass.services.async_call("switch", "turn_on", {"entity_id": switch}, blocking=True)
    await hass.async_block_till_done()
    week = hass.states.get("sensor.rituals_alex_week")
    # Monday 8:00 came before the pause: missed. Tuesday and Wednesday: nothing.
    assert week.attributes["missed"] == 1
    rituals = week.attributes["rituals"]
    assert rituals == [{"name": "Daily", "kind": "intake", "done": 0, "due": 1,
                        "skipped": 0, "missed": 1, "streak": 0}]
    assert entry.runtime_data.pauses_of(rid(entry, "Daily")) == (
        (paris(2, 9), paris(5, 7)),)


async def test_anchor_follows_the_entity(hass: HomeAssistant, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    hass.states.async_set("sensor.wake_up", paris(2, 6, 30).isoformat(),
                          {"device_class": "timestamp"})
    entry = await start(hass, freezer, paris(2, 5), [
        sub("Water", paris(1, 0), anchor_entity="sensor.wake_up", anchor_offset=10,
            anchor_fallback="07:00", times=[])])
    manager = entry.runtime_data
    first = manager.today()[0]
    assert first.due == paris(2, 6, 40)
    assert first.id.endswith(":2026-03-02:a0")
    manager.async_complete(first.id)
    hass.states.async_set("sensor.wake_up", paris(2, 7, 15).isoformat())
    await hass.async_block_till_done()
    moved = manager.today()[0]
    assert moved.id == first.id and moved.due == paris(2, 7, 25)
    assert moved.state.value == "done"
    hass.states.async_set("sensor.wake_up", "unavailable")
    await hass.async_block_till_done()
    assert manager.today()[0].due == paris(2, 7)
    assert manager.anchor_status(rid(entry, "Water"))[0]["fallback"] is True
    anchors = hass.states.get("sensor.water_next").attributes["anchors"]
    assert anchors == [{"entity_id": "sensor.wake_up", "offset": 10, "time": "07:00",
                        "fallback": True}]


async def test_devices_linked_by_id(hass: HomeAssistant, freezer) -> None:
    entry = await start(hass, freezer, paris(2, 9), [sub("Daily", paris(1, 0),
                                                         times=["08:00"])])
    registry = dr.async_get(hass)
    person = registry.async_get_device(identifiers={(DOMAIN, entry.entry_id)})
    ritual = registry.async_get_device(identifiers={(DOMAIN, rid(entry, "Daily"))})
    assert ritual.via_device_id == person.id


async def test_weekly_report_and_last_week(hass: HomeAssistant, freezer) -> None:
    entry = await start(hass, freezer, paris(9, 9), [
        sub("Daily", paris(1, 0), times=["08:00"]),
        sub("Quota", paris(1, 0), kind="activity", rhythm="weekly_quota", target=3,
            hint_time="17:00:00"),
        sub("Landmark", paris(1, 0), times=["12:00"], track=False, profile="none"),
    ])
    manager = entry.runtime_data
    last = hass.states.get("sensor.rituals_alex_last_week")
    assert last.attributes["period_start"] == "2026-03-02"
    assert last.attributes["period_end"] == "2026-03-08"
    rows = {r["name"]: r for r in last.attributes["rituals"]}
    assert set(rows) == {"Daily", "Quota"}  # the landmark is not counted
    assert rows["Daily"]["due"] == 7 and rows["Daily"]["missed"] == 7
    assert rows["Quota"] == {"name": "Quota", "kind": "activity", "done": 0, "due": 3,
                             "skipped": 0, "missed": 3, "streak": 0, "quota": True}
    assert float(last.state) == 0.0
    # This week, after a completion.
    manager.async_complete(manager.today()[0].id)
    await hass.async_block_till_done()
    week = hass.states.get("sensor.rituals_alex_week")
    daily = next(r for r in week.attributes["rituals"] if r["name"] == "Daily")
    assert (daily["done"], daily["due"]) == (1, 1)
    assert week.attributes["sessions"] == []


@pytest.mark.parametrize("profile", ["none"])
async def test_landmark_shows_in_calendar_only(hass: HomeAssistant, freezer,
                                               profile: str) -> None:
    await start(hass, freezer, paris(2, 9), [
        sub("Landmark", paris(1, 0), times=["12:00"], track=False, profile=profile)])
    items = await hass.services.async_call(
        "todo", "get_items", {"entity_id": "todo.rituals_alex"}, blocking=True,
        return_response=True)
    assert items["todo.rituals_alex"]["items"] == []
    events = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": "calendar.rituals_alex", "start_date_time": paris(2, 0).isoformat(),
         "end_date_time": (paris(2, 0) + timedelta(days=1)).isoformat()},
        blocking=True, return_response=True)
    assert [e["summary"] for e in events["calendar.rituals_alex"]["events"]] == ["Landmark"]
    assert hass.states.get("sensor.rituals_alex_today").attributes["total"] == 0
