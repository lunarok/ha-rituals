"""The single grouped notification, end to end."""

from datetime import datetime, timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

DOMAIN = "rituals"


def ritual(name: str, at: str, profile: str = "simple") -> ConfigSubentryData:
    return ConfigSubentryData(
        subentry_type="ritual", title=name, unique_id=None,
        data={"created_at": "2026-01-01T00:00:00+01:00", "name": name, "kind": "intake", "rhythm": "daily", "times": [at],
              "profile": profile},
    )


async def setup(hass: HomeAssistant, freezer: FrozenDateTimeFactory, start: datetime,
                **options) -> tuple[MockConfigEntry, list[ServiceCall]]:
    freezer.move_to(start)
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]}
    )
    calls = async_mock_service(hass, "notify", "mobile_app_alex")
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"},
        unique_id="person.alex",
        options={"notify_service": "notify.mobile_app_alex", "group_window": 5,
                 "insistent_delays": "15, 45", **options},
        subentries_data=[ritual("A", "08:00"), ritual("B", "08:00", "insistent"),
                         ritual("C", "08:30")],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry, calls


async def tick(hass: HomeAssistant, freezer: FrozenDateTimeFactory, moment: datetime) -> None:
    freezer.move_to(moment)
    async_fire_time_changed(hass, moment)
    await hass.async_block_till_done()


def lines(call: ServiceCall) -> list[str]:
    return call.data["message"].split("\n")


@pytest.fixture
async def paris(hass: HomeAssistant):
    await hass.config.async_set_time_zone("Europe/Paris")
    tz = dt_util.get_time_zone("Europe/Paris")
    return lambda h, m=0: datetime(2026, 3, 2, h, m, tzinfo=tz)


async def test_spec_scenario(hass: HomeAssistant, freezer: FrozenDateTimeFactory,
                             paris) -> None:
    entry, calls = await setup(hass, freezer, paris(7, 50))
    assert calls == []

    await tick(hass, freezer, paris(8, 0))
    assert len(calls) == 1
    first = calls[-1]
    assert lines(first) == ["• A", "• B"]
    assert first.data["data"]["alert_once"] is False
    tag = first.data["data"]["tag"]
    actions = first.data["data"]["actions"]
    assert [a["action"] for a in actions][2] == "URI"
    assert [a["action"].split("|")[1] for a in actions[:2]] == ["done", "snooze"]
    # "Open" leads to the panel, on this person.
    assert actions[2]["uri"] == f"/rituals?person={entry.entry_id}"
    assert first.data["data"]["clickAction"] == actions[2]["uri"]

    # A ticked in the to-do list at 8:10: silent update, B only, single-item buttons.
    await tick(hass, freezer, paris(8, 10))
    items = await hass.services.async_call(
        "todo", "get_items", {"entity_id": "todo.rituals_alex"},
        blocking=True, return_response=True,
    )
    uid_a = next(i["uid"] for i in items["todo.rituals_alex"]["items"]
                 if i["summary"].startswith("A"))
    await hass.services.async_call(
        "todo", "update_item",
        {"entity_id": "todo.rituals_alex", "item": uid_a, "status": "completed"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert len(calls) == 2
    assert lines(calls[-1]) == ["• B"]
    assert calls[-1].data["data"]["alert_once"] is True
    assert calls[-1].data["data"]["tag"] == tag
    assert [a["action"].split("|")[1] for a in calls[-1].data["data"]["actions"]] == [
        "done", "snooze", "skip"]
    # A single ritual left: tapping opens the panel straight on it.
    ritual_b = next(s.subentry_id for s in entry.subentries.values() if s.title == "B")
    assert calls[-1].data["data"]["clickAction"] == (
        f"/rituals?person={entry.entry_id}&ritual={ritual_b}")

    # 8:15: follow-up of B (insistent), audible.
    await tick(hass, freezer, paris(8, 15))
    assert len(calls) == 3
    assert lines(calls[-1]) == ["• B (reminder)"]
    assert calls[-1].data["data"]["alert_once"] is False

    # 8:30: C is due, B still there: one notification for both.
    await tick(hass, freezer, paris(8, 30))
    assert len(calls) == 4
    # Due now first, then the follow-up; the title gives this reminder.
    assert lines(calls[-1]) == ["• C", "• B (reminder)"]
    assert calls[-1].data["title"] == "Rituals · 08:30"
    done = calls[-1].data["data"]["actions"][0]
    assert done["title"] == "All done"

    # "All done" from the phone: everything closed, notification cleared.
    hass.bus.async_fire("mobile_app_notification_action", {"action": done["action"]})
    await hass.async_block_till_done()
    assert calls[-1].data["message"] == "clear_notification"
    assert calls[-1].data["data"] == {"tag": tag}
    assert hass.states.get("sensor.rituals_alex_today").state == "100.0"

    # 8:45 (B's second follow-up) and later: nothing more.
    count = len(calls)
    await tick(hass, freezer, paris(9, 0))
    assert len(calls) == count


async def test_snooze_button(hass: HomeAssistant, freezer: FrozenDateTimeFactory,
                             paris) -> None:
    entry, calls = await setup(hass, freezer, paris(7, 50), snooze_minutes=20)
    await tick(hass, freezer, paris(8, 0))
    hass.bus.async_fire(
        "mobile_app_notification_action", {"action": f"RITUALS|snooze|{entry.entry_id}|*"}
    )
    await hass.async_block_till_done()
    assert calls[-1].data["message"] == "clear_notification"
    await tick(hass, freezer, paris(8, 20))
    assert lines(calls[-1]) == ["• A", "• B"]
    assert calls[-1].data["data"]["alert_once"] is False


async def test_quiet_hours_and_privacy(hass: HomeAssistant, freezer: FrozenDateTimeFactory,
                                       paris) -> None:
    _, calls = await setup(hass, freezer, paris(7, 50), quiet_start="22:00:00",
                           quiet_end="08:20:00", hide_on_lockscreen=True)
    await tick(hass, freezer, paris(8, 0))
    assert calls == []
    await tick(hass, freezer, paris(8, 20))
    assert len(calls) == 1
    # B's first follow-up (8:15) fell in the quiet hours.
    assert lines(calls[-1]) == ["• A", "• B (reminder)"]
    assert calls[-1].data["data"]["visibility"] == "private"


async def test_no_service_no_notification(hass: HomeAssistant,
                                          freezer: FrozenDateTimeFactory, paris) -> None:
    _, calls = await setup(hass, freezer, paris(7, 50), notify_service="")
    await tick(hass, freezer, paris(8, 0))
    assert calls == []



def press(hass: HomeAssistant, action: str) -> None:
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})


async def setup_with(hass: HomeAssistant, freezer: FrozenDateTimeFactory, start: datetime,
                     subentries: list) -> tuple[MockConfigEntry, list[ServiceCall]]:
    freezer.move_to(start)
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    calls = async_mock_service(hass, "notify", "mobile_app_alex")
    entry = MockConfigEntry(domain=DOMAIN, title="Alex", data={"person": "person.alex"},
                            unique_id="person.alex",
                            options={"notify_service": "notify.mobile_app_alex"},
                            subentries_data=subentries)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry, calls


def weekly(name: str, hint: str) -> ConfigSubentryData:
    return ConfigSubentryData(
        subentry_type="ritual", title=name, unique_id=None,
        data={"created_at": "2026-01-01T00:00:00+01:00", "name": name, "kind": "activity",
              "rhythm": "weekly_quota", "target": 2, "hint_time": hint,
              "profile": "simple"})


async def test_quota_does_not_ride_along(hass: HomeAssistant,
                                         freezer: FrozenDateTimeFactory, paris) -> None:
    """A quota reminded in the morning is not listed with an afternoon ritual."""
    entry, calls = await setup_with(hass, freezer, paris(10, 50), [
        weekly("Grip", "11:00:00"), ritual("Swim", "17:30")])
    await tick(hass, freezer, paris(11, 0))
    assert calls[-1].data["title"] == "Rituals · 11:00"
    assert lines(calls[-1]) == ["• Grip (0/2 this week)"]
    await tick(hass, freezer, paris(17, 30))
    assert calls[-1].data["title"] == "Rituals · 17:30"
    assert lines(calls[-1]) == ["• Swim"]
    actions = calls[-1].data["data"]["actions"]
    assert [a["title"] for a in actions] == ["Done", "Snooze 30 min", "Skip"]
    press(hass, actions[0]["action"])
    await hass.async_block_till_done()
    grip = next(o for o in entry.runtime_data.today() if o.quota)
    assert grip.count == 0  # untouched


async def test_quota_at_the_same_time(hass: HomeAssistant,
                                      freezer: FrozenDateTimeFactory, paris) -> None:
    """Listed together: Done validates the timed ritual, not the quota."""
    entry, calls = await setup_with(hass, freezer, paris(17, 20), [
        weekly("Grip", "17:30:00"), ritual("Swim", "17:30")])
    await tick(hass, freezer, paris(17, 30))
    assert lines(calls[-1]) == ["• Swim", "• Grip (0/2 this week)"]
    actions = calls[-1].data["data"]["actions"]
    # Two lines, one only along: one Done button per line, then Open.
    assert [a["title"] for a in actions] == ["✓ Swim", "✓ Grip", "Open"]
    press(hass, actions[0]["action"])
    await hass.async_block_till_done()
    manager = entry.runtime_data
    assert next(o for o in manager.today() if o.quota).count == 0
    assert all(o.state.value == "done" for o in manager.today() if not o.quota)
    # Next day at 17:30, both are reminded again.
    await tick(hass, freezer, paris(17, 29) + timedelta(days=1))
    await tick(hass, freezer, paris(17, 30) + timedelta(days=1))
    assert lines(calls[-1]) == ["• Swim", "• Grip (0/2 this week)"]


async def test_late_item_keeps_its_time(hass: HomeAssistant,
                                        freezer: FrozenDateTimeFactory, paris) -> None:
    entry, calls = await setup_with(hass, freezer, paris(11, 50), [
        ritual("Lunch", "12:00"), ritual("Dinner", "19:00"), ritual("Tea", "19:00")])
    await tick(hass, freezer, paris(12, 0))
    await tick(hass, freezer, paris(19, 0))
    assert calls[-1].data["title"] == "Rituals · 19:00"
    assert lines(calls[-1]) == ["• Dinner", "• Tea", "• Lunch (since 12:00)"]
    actions = calls[-1].data["data"]["actions"]
    # Done validates what is due at 19:00 only: "✓ 2", not "All done".
    assert [a["title"] for a in actions] == ["✓ 2", "Snooze 30 min", "Open"]
    press(hass, actions[0]["action"])
    await hass.async_block_till_done()
    states = {entry.runtime_data.rituals[o.ritual_id].name: o.state.value
              for o in entry.runtime_data.today()}
    assert states == {"Lunch": "pending", "Dinner": "done", "Tea": "done"}
    # Answered: the late item does not stay on the phone.
    assert calls[-1].data["message"] == "clear_notification"


async def test_quota_alone_done_counts(hass: HomeAssistant,
                                       freezer: FrozenDateTimeFactory, paris) -> None:
    entry, calls = await setup_with(hass, freezer, paris(10, 50), [weekly("Grip", "11:00:00")])
    await tick(hass, freezer, paris(11, 0))
    actions = calls[-1].data["data"]["actions"]
    assert actions[0]["title"] == "Done"
    press(hass, actions[0]["action"])
    await hass.async_block_till_done()
    assert next(o for o in entry.runtime_data.today() if o.quota).count == 1


async def test_late_items_leave_after_one_more_reminder(
        hass: HomeAssistant, freezer: FrozenDateTimeFactory, paris) -> None:
    """Ignored reminders do not pile up all day: a late item rides along once
    with another ritual's reminder, then leaves the notification."""
    entry, calls = await setup_with(hass, freezer, paris(6, 50), [
        ritual("Vit", "07:00"), ritual("Walk", "08:00"), ritual("Tea", "10:00"),
        ritual("Lunch", "12:00")])
    await tick(hass, freezer, paris(7, 0))
    assert lines(calls[-1]) == ["• Vit"]
    await tick(hass, freezer, paris(8, 0))
    assert lines(calls[-1]) == ["• Walk", "• Vit (since 07:00)"]
    await tick(hass, freezer, paris(10, 0))
    assert lines(calls[-1]) == ["• Tea", "• Walk (since 08:00)"]
    await tick(hass, freezer, paris(12, 0))
    assert lines(calls[-1]) == ["• Lunch", "• Tea (since 10:00)"]
    # Still open in the panel and the to-do list.
    states = {entry.runtime_data.rituals[o.ritual_id].name: o.state.value
              for o in entry.runtime_data.today()}
    assert states["Vit"] == "pending"


async def test_done_on_several_items_updates_once(
        hass: HomeAssistant, freezer: FrozenDateTimeFactory, paris) -> None:
    """Done on several lines closes them all, then one update: the
    notification does not come back for a moment with what was left."""
    _entry, calls = await setup_with(hass, freezer, paris(6, 50), [
        ritual("Wake", "07:00", "insistent"), ritual("Tea", "07:00", "insistent"),
        ritual("Walk", "07:15")])
    await tick(hass, freezer, paris(7, 0))
    await tick(hass, freezer, paris(7, 15))
    assert lines(calls[-1]) == ["• Walk", "• Tea (reminder)", "• Wake (reminder)"]
    actions = calls[-1].data["data"]["actions"]
    assert actions[0]["title"] == "All done"
    count = len(calls)
    press(hass, actions[0]["action"])
    await hass.async_block_till_done()
    assert [c.data["message"] for c in calls[count:]] == ["clear_notification"]
