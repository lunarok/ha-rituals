"""The Rituals integration: habit and wellbeing routine tracker."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .const import CONF_NOTIFY_SERVICE, DOMAIN
from .frontend import async_register_frontend, async_remove_panel
from .manager import RitualsManager
from .notifier import RitualsNotifier
from .repairs import async_check_notify_service, async_remove_entry_issues
from .services import async_setup_services
from .websocket import async_register_websocket

PLATFORMS: list[Platform] = [
    Platform.CALENDAR,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TODO,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type RitualsConfigEntry = ConfigEntry[RitualsManager]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the integration (services)."""
    async_setup_services(hass)
    async_register_websocket(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: RitualsConfigEntry) -> bool:
    """Set up one person."""
    manager = RitualsManager(hass, entry)
    await manager.async_load()
    entry.runtime_data = manager
    _async_register_devices(hass, entry, manager)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    notifier = RitualsNotifier(hass, manager)
    notifier.async_start()
    await async_register_frontend(hass)
    entry.async_on_unload(notifier.async_stop)
    # Phone services register late at startup: check once everything is up.
    @callback
    def _check_notify(_hass: HomeAssistant) -> None:
        async_check_notify_service(hass, entry, entry.options.get(CONF_NOTIFY_SERVICE))

    entry.async_on_unload(async_at_started(hass, _check_notify))
    # Options and added/removed/edited rituals: reload.
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


def _async_register_devices(hass: HomeAssistant, entry: RitualsConfigEntry,
                            manager: RitualsManager) -> None:
    """Create the person device, then the ritual devices linked to it.

    The link is given by device id (``via_device`` in DeviceInfo is
    deprecated): entities then only refer to their device by identifier.
    """
    registry = dr.async_get(hass)
    person = registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=f"Rituals {entry.title}",
        entry_type=dr.DeviceEntryType.SERVICE,
    )
    for ritual_id, cfg in manager.rituals.items():
        device = registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            config_subentry_id=ritual_id,
            identifiers={(DOMAIN, ritual_id)},
            name=cfg.name,
            model=cfg.kind.value,
            entry_type=dr.DeviceEntryType.SERVICE,
        )
        if device.via_device_id != person.id:
            registry.async_update_device(device.id, via_device_id=person.id)


async def _async_reload(hass: HomeAssistant, entry: RitualsConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: RitualsConfigEntry) -> bool:
    """Unload one person."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_unload()
        others = [
            e for e in hass.config_entries.async_loaded_entries(DOMAIN)
            if e.entry_id != entry.entry_id
        ]
        if not others:
            async_remove_panel(hass)
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: RitualsConfigEntry) -> None:
    """Delete stored history and open issues when a person is removed."""
    async_remove_entry_issues(hass, entry.entry_id)
    from homeassistant.helpers.storage import Store

    from .const import STORAGE_VERSION

    await Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}").async_remove()
    await Store(
        hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}.programs"
    ).async_remove()
