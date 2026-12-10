"""Repair issues and diagnostics."""

from datetime import datetime
from types import SimpleNamespace

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

DOMAIN = "rituals"


async def setup(hass: HomeAssistant, freezer: FrozenDateTimeFactory,
                service: str = "notify.mobile_app_alex") -> MockConfigEntry:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 3, 2, 7, 0, tzinfo=dt_util.get_time_zone("Europe/Paris")))
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]})
    entry = MockConfigEntry(
        domain=DOMAIN, title="Alex", data={"person": "person.alex"}, unique_id="person.alex",
        options={"notify_service": service},
        subentries_data=[ConfigSubentryData(
            subentry_type="ritual", title="Vitamin", unique_id=None,
            data={"created_at": "2026-01-01T00:00:00+01:00", "name": "Vitamin",
                  "kind": "intake", "rhythm": "daily", "times": ["08:00"],
                  "profile": "simple", "dose": "1 drop", "instructions": "**secret**"})])
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def notify_issue(hass: HomeAssistant, entry: MockConfigEntry):
    return ir.async_get(hass).async_get_issue(DOMAIN, f"notify_service_missing_{entry.entry_id}")


async def test_missing_notify_service(hass: HomeAssistant, freezer) -> None:
    entry = await setup(hass, freezer)
    issue = notify_issue(hass, entry)
    assert issue is not None
    assert issue.translation_placeholders == {"person": "Alex",
                                              "service": "notify.mobile_app_alex"}

    # The phone comes back: the next notification clears the issue and is sent.
    calls = async_mock_service(hass, "notify", "mobile_app_alex")
    freezer.move_to(datetime(2026, 3, 2, 8, 0, 30, tzinfo=dt_util.get_time_zone("Europe/Paris")))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert calls
    assert notify_issue(hass, entry) is None

    await hass.config_entries.async_remove(entry.entry_id)
    assert notify_issue(hass, entry) is None


async def test_existing_service_no_issue(hass: HomeAssistant, freezer) -> None:
    async_mock_service(hass, "notify", "mobile_app_alex")
    entry = await setup(hass, freezer)
    assert notify_issue(hass, entry) is None


async def test_legacy_dashboard_resource(hass: HomeAssistant) -> None:
    from custom_components.rituals.repairs import async_check_legacy_resources

    items = [{"url": "/local/other.js"}, {"url": "/rituals_static/rituals-card.js"}]
    hass.data["lovelace"] = SimpleNamespace(
        resources=SimpleNamespace(loaded=True, async_items=lambda: items))
    await async_check_legacy_resources(hass)
    issue = ir.async_get(hass).async_get_issue(DOMAIN, "legacy_resource")
    assert issue.translation_placeholders == {"url": "/rituals_static/rituals-card.js"}
    items.pop()
    await async_check_legacy_resources(hass)
    assert ir.async_get(hass).async_get_issue(DOMAIN, "legacy_resource") is None


async def test_diagnostics(hass: HomeAssistant, freezer) -> None:
    from custom_components.rituals.diagnostics import async_get_config_entry_diagnostics

    async_mock_service(hass, "notify", "mobile_app_alex")
    entry = await setup(hass, freezer)
    data = await async_get_config_entry_diagnostics(hass, entry)
    text = str(data)
    assert "secret" not in text and "1 drop" not in text and "Vitamin" not in text
    assert "person.alex" not in text and "mobile_app_alex" not in text
    assert data["notify_service_available"] is True
    (ritual,) = data["rituals"].values()
    assert ritual["config"]["rhythm"] == "daily" and ritual["config"]["name"] == "**REDACTED**"
    assert data["today"][0]["state"] == "pending"
