"""Calendar events carry the ritual's content, then its state."""

from datetime import datetime

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "rituals"
CREATED = "2026-01-01T00:00:00+01:00"


def paris(day: int, h: int, m: int = 0) -> datetime:
    """March 2026: Monday 2 to Sunday 8."""
    return datetime(2026, 3, day, h, m, tzinfo=dt_util.get_time_zone("Europe/Paris"))


def sub(name: str, **data) -> ConfigSubentryData:
    return ConfigSubentryData(subentry_type="ritual", title=name, unique_id=None, data={
        "created_at": CREATED, "name": name, "kind": "intake", "rhythm": "daily",
        "profile": "simple", **data})


async def setup(hass: HomeAssistant, freezer: FrozenDateTimeFactory, now: datetime,
                language: str = "en") -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    hass.config.language = language
    freezer.move_to(now)
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(domain=DOMAIN, title="Alex", data={"person": "person.alex"},
                            unique_id="person.alex", subentries_data=[
        sub("Vitamin", times=["08:00"], dose="1 drop",
            instructions="With breakfast.\nShake first.", link="https://example.org"),
        sub("Landmark", kind="activity", times=["12:00"], track=False, profile="none",
            instructions="Lunch break."),
        sub("Walk", kind="activity", rhythm="weekly_quota", target=3,
            hint_time="17:00:00", duration=30),
    ])
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def events(hass: HomeAssistant, start: datetime, end: datetime) -> list[dict]:
    result = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": "calendar.rituals_alex", "start_date_time": start.isoformat(),
         "end_date_time": end.isoformat()},
        blocking=True, return_response=True)
    return result["calendar.rituals_alex"]["events"]


def by_summary(items: list[dict], prefix: str) -> list[dict]:
    return [e for e in items if e["summary"].startswith(prefix)]


async def test_description_and_state(hass: HomeAssistant, freezer) -> None:
    entry = await setup(hass, freezer, paris(4, 7))
    day = await events(hass, paris(4, 0), paris(5, 0))
    vitamin = by_summary(day, "Vitamin")[0]
    assert vitamin["description"] == (
        "1 drop\nWith breakfast.\nShake first.\nhttps://example.org\nTo do")
    # A landmark: its instructions only, no state line.
    assert by_summary(day, "Landmark")[0]["description"] == "Lunch break."

    manager = entry.runtime_data
    freezer.move_to(paris(4, 8, 12))
    manager.async_complete(manager.today()[0].id)
    await hass.async_block_till_done()
    vitamin = by_summary(await events(hass, paris(4, 0), paris(5, 0)), "Vitamin")[0]
    assert vitamin["description"].endswith("\nDone at 08:12")
    # Yesterday's open occurrence is missed.
    yesterday = by_summary(await events(hass, paris(3, 0), paris(4, 0)), "Vitamin")[0]
    assert yesterday["description"].endswith("\nMissed")


async def test_translated(hass: HomeAssistant, freezer) -> None:
    await setup(hass, freezer, paris(4, 7), language="fr")
    day = await events(hass, paris(4, 0), paris(5, 0))
    assert by_summary(day, "Vitamin")[0]["description"].endswith("\nÀ faire")
    assert by_summary(day, "Walk")[0]["description"] == "0/3 cette semaine"


async def test_weekly_quota_one_event_per_day(hass: HomeAssistant, freezer) -> None:
    entry = await setup(hass, freezer, paris(4, 9))  # Wednesday
    manager = entry.runtime_data
    walk = next(o for o in manager.today() if o.quota)
    manager.async_complete(walk.id)
    await hass.async_block_till_done()
    week = by_summary(await events(hass, paris(2, 0), paris(9, 0)), "Walk")
    # Monday and Tuesday: nothing. Wednesday: done. Thursday to Sunday: proposed.
    starts = [e["start"][:16] for e in week]
    assert starts == [f"2026-03-0{d}T17:00" for d in range(4, 9)]
    assert week[0]["description"] == "Done"
    assert week[1]["description"] == "1/3 this week"
    assert week[1]["end"][:16] == "2026-03-05T17:30"  # duration
    # Quota reached: only the days it was done on remain.
    for day in (5, 6):
        freezer.move_to(paris(day, 18))
        manager.async_complete(next(o for o in manager.today() if o.quota).id)
    await hass.async_block_till_done()
    week = by_summary(await events(hass, paris(2, 0), paris(9, 0)), "Walk")
    assert [e["start"][8:10] for e in week] == ["04", "05", "06"]
    assert all(e["description"] == "Done" for e in week)
    assert all(e["summary"] == "Walk (3/3)" for e in week)


async def test_markdown_instructions_become_plain_text(hass: HomeAssistant, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(paris(4, 7))
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(domain=DOMAIN, title="Alex", data={"person": "person.alex"},
                            unique_id="person.alex", subentries_data=[
        sub("Stretch", kind="activity", times=["08:00"], instructions=(
            "### Warm-up\n4 sets of **10**\n\n1. **Squat**, *slow*\n2. Push-up\n"
            "- [Video](https://example.org/v)\n> **Careful**: no pain")),
    ])
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    stretch = by_summary(await events(hass, paris(4, 0), paris(5, 0)), "Stretch")[0]
    assert stretch["description"] == (
        "Warm-up\n4 sets of 10\n\n1. Squat, slow\n2. Push-up\n"
        "- Video (https://example.org/v)\nCareful: no pain\nTo do")
