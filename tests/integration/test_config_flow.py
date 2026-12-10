"""Config flow: person, options, ritual subentry."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

DOMAIN = "rituals"


async def test_person_and_ritual_flow(hass: HomeAssistant) -> None:
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]}
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"person": "person.alex"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Alex"
    entry = result["result"]
    await hass.async_block_till_done()

    # Same person twice is refused.
    again = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    again = await hass.config_entries.flow.async_configure(
        again["flow_id"], {"person": "person.alex"}
    )
    assert again["type"] is FlowResultType.ABORT

    # Ritual subentry: weekdays rhythm, invalid time first.
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "ritual"), context={"source": config_entries.SOURCE_USER}
    )
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"],
        {"name": "Stretching", "kind": "activity", "rhythm": "weekdays", "profile": "insistent",
         "track": True},
    )
    assert flow["step_id"] == "schedule"
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"weekdays": ["mon", "thu"], "times": ["25:00"]}
    )
    assert flow["errors"] == {"times": "invalid_time"}
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"weekdays": ["mon", "thu"]}
    )
    assert flow["errors"] == {"base": "no_time"}
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"weekdays": ["mon", "thu"], "times": ["7:30", "18:00"]}
    )
    assert flow["step_id"] == "details"
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {"duration": 10}
    )
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    sub = next(iter(entry.subentries.values()))
    assert sub.data["times"] == ["07:30", "18:00"]
    assert sub.data["created_at"].startswith(str(dt_util.now().date()))
    assert len(hass.states.async_all("switch")) == 1

    # Options.
    opts = await hass.config_entries.options.async_init(entry.entry_id)
    opts = await hass.config_entries.options.async_configure(
        opts["flow_id"],
        {"group_window": 5, "insistent_delays": "10, x", "hide_on_lockscreen": False,
         "retention_days": 365},
    )
    assert opts["errors"] == {"insistent_delays": "invalid_delays"}
    opts = await hass.config_entries.options.async_configure(
        opts["flow_id"],
        {"group_window": 5, "insistent_delays": "10, 30", "hide_on_lockscreen": True,
         "retention_days": 365},
    )
    assert opts["type"] is FlowResultType.CREATE_ENTRY


async def test_landmark_and_anchor(hass: HomeAssistant) -> None:
    """Not tracked + no reminder is accepted; times can follow an entity."""
    assert await async_setup_component(
        hass, "person", {"person": [{"id": "alex", "name": "Alex"}]}
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"person": "person.alex"}
    )
    entry = result["result"]
    await hass.async_block_till_done()
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "ritual"), context={"source": config_entries.SOURCE_USER}
    )
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"],
        {"name": "Landmark", "kind": "activity", "rhythm": "daily", "profile": "none",
         "track": False},
    )
    assert flow["step_id"] == "schedule"
    flow = await hass.config_entries.subentries.async_configure(
        flow["flow_id"],
        {"anchor_entity": "sensor.wake_up", "anchor_offset": -10.0,
         "anchor_fallback": "07:00:00"},
    )
    assert flow["step_id"] == "details"
    flow = await hass.config_entries.subentries.async_configure(flow["flow_id"], {})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    sub = next(iter(entry.subentries.values()))
    assert sub.data["anchor_entity"] == "sensor.wake_up"
    assert sub.data["anchor_offset"] == -10
    assert sub.data["anchor_fallback"] == "07:00"
    assert sub.data["times"] == []
