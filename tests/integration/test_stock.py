"""Stock of an intake: consumed by each take, restocked, low warning."""

from datetime import datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
    async_mock_service,
)

DOMAIN = "rituals"


def paris(h: int, m: int = 0) -> datetime:
    return datetime(2026, 3, 2, h, m, tzinfo=dt_util.get_time_zone("Europe/Paris"))


def sub(name: str, **data) -> ConfigSubentryData:
    return ConfigSubentryData(subentry_type="ritual", title=name, unique_id=None, data={
        "created_at": "2026-01-01T00:00:00+01:00", "name": name, "kind": "intake",
        "rhythm": "daily", "profile": "simple", **data})


@pytest.fixture
async def entry(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(paris(7))
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"}, unique_id="person.alex",
        options={"notify_service": "notify.mobile_app_alex"},
        subentries_data=[
            # Two capsules a day, one at each take.
            sub("Omega", times=["08:00", "20:00"], dose="1 capsule",
                stock_per_take=1, stock_unit="capsules", stock_alert_days=7),
            sub("Water", rhythm="daily_quota", target=3, stock_per_take=0.5),
            sub("Plain", times=["09:00"]),
        ])
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def ritual(entry: MockConfigEntry, title: str) -> str:
    return next(s.subentry_id for s in entry.subentries.values() if s.title == title)


def device(hass: HomeAssistant, ritual_id: str) -> str:
    return dr.async_get(hass).async_get_device(identifiers={(DOMAIN, ritual_id)}).id


async def restock(hass: HomeAssistant, ritual_id: str, quantity: float, mode: str = "add"):
    await hass.services.async_call(DOMAIN, "restock", {
        "ritual": device(hass, ritual_id), "quantity": quantity, "mode": mode}, blocking=True)
    await hass.async_block_till_done()


async def test_stock_consumed_and_restocked(hass: HomeAssistant, entry) -> None:
    manager = entry.runtime_data
    omega = ritual(entry, "Omega")
    state = hass.states.get("sensor.omega_stock")
    assert state.state == "unknown"
    assert state.attributes["unit_of_measurement"] == "capsules"
    assert hass.states.get("sensor.plain_stock") is None  # stock not followed

    # Nothing entered yet: a take does not invent a stock.
    morning = next(o for o in manager.today() if o.ritual_id == omega)
    manager.async_complete(morning.id)
    assert manager.stock(omega)["quantity"] is None
    manager.async_reopen(morning.id)

    await restock(hass, omega, 30)
    await restock(hass, omega, 10)  # a second box
    assert manager.stock(omega)["quantity"] == 40
    assert manager.stock(omega)["days_left"] == 20  # 2 a day

    manager.async_complete(morning.id)
    manager.async_complete(morning.id)  # already done: not counted twice
    await hass.async_block_till_done()
    state = hass.states.get("sensor.omega_stock")
    assert float(state.state) == 39
    assert state.attributes["days_left"] == 19.5 and state.attributes["low"] is False
    manager.async_reopen(morning.id)  # undo gives it back
    assert manager.stock(omega)["quantity"] == 40

    await restock(hass, omega, 12, "set")
    assert manager.stock(omega)["quantity"] == 12


async def test_daily_quota_consumes_each_take(hass: HomeAssistant, entry) -> None:
    manager = entry.runtime_data
    water = ritual(entry, "Water")
    await restock(hass, water, 10)
    occ = next(o for o in manager.today() if o.ritual_id == water)
    manager.async_complete(occ.id)
    manager.async_complete(occ.id)
    assert manager.stock(water)["quantity"] == 9
    manager.async_reopen(occ.id)
    assert manager.stock(water)["quantity"] == 9.5


async def test_low_stock_event_and_notification(hass: HomeAssistant, entry, freezer) -> None:
    calls = async_mock_service(hass, "notify", "mobile_app_alex")
    events = async_capture_events(hass, "rituals_stock_low")
    manager = entry.runtime_data
    omega = ritual(entry, "Omega")
    await restock(hass, omega, 15)  # 7.5 days: not yet low
    morning = next(o for o in manager.today() if o.ritual_id == omega)
    manager.async_complete(morning.id)  # 14 left = 7 days: low
    await hass.async_block_till_done()
    assert len(events) == 1
    assert events[0].data["ritual"] == "Omega" and events[0].data["days_left"] == 7
    evening = next(o for o in manager.today() if o.ritual_id == omega and o.is_open)
    manager.async_complete(evening.id)  # still low: no second event
    manager.async_reopen(evening.id)
    await hass.async_block_till_done()
    assert len(events) == 1

    freezer.move_to(paris(20, 0, ))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert "Omega — 1 capsule (stock: 7 d left)" in calls[-1].data["message"]


async def test_restock_errors_and_websocket(hass: HomeAssistant, entry, hass_ws_client) -> None:
    with pytest.raises(ServiceValidationError):
        await restock(hass, ritual(entry, "Plain"), 10)
    omega = ritual(entry, "Omega")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "rituals/restock", "entry_id": entry.entry_id,
                                    "ritual_id": omega, "quantity": 20, "mode": "set"})
    result = (await client.receive_json())["result"]["stock"]
    assert (result["quantity"], result["unit"], result["days_left"]) == (20, "capsules", 10)
    await client.send_json_auto_id({"type": "rituals/today", "entry_id": entry.entry_id})
    items = (await client.receive_json())["result"]["items"]
    assert next(i for i in items if i["name"] == "Omega")["stock"]["quantity"] == 20
    assert next(i for i in items if i["name"] == "Plain")["stock"] is None
