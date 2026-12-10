"""Base entities."""

from __future__ import annotations

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.util import slugify

from .const import DOMAIN
from .manager import RitualsManager


def person_slug(manager: RitualsManager) -> str:
    """Object id fragment of the person (``person.cedric`` -> ``cedric``)."""
    return slugify(manager.person_entity_id.split(".", 1)[-1])


class RitualsEntity(Entity):
    """Common behaviour: refresh when the manager changes."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        self.manager = manager

    def _refresh(self) -> None:
        """Recompute cached ``_attr_*`` values from the manager."""

    @callback
    def _handle_update(self) -> None:
        self._refresh()
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Compute the initial state and subscribe to manager updates."""
        self._refresh()
        self.async_on_remove(self.manager.async_add_listener(self._handle_update))


class PersonEntity(RitualsEntity):
    """Entity attached to the person device."""

    def __init__(self, manager: RitualsManager, key: str) -> None:
        """Initialize."""
        super().__init__(manager)
        entry = manager.entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"Rituals {entry.title}",
            entry_type=DeviceEntryType.SERVICE,
        )


class RitualEntity(RitualsEntity):
    """Entity attached to one ritual device."""

    def __init__(self, manager: RitualsManager, ritual_id: str, key: str) -> None:
        """Initialize."""
        super().__init__(manager)
        self.ritual_id = ritual_id
        cfg = manager.rituals[ritual_id]
        self._attr_unique_id = f"{ritual_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, ritual_id)},
            name=cfg.name,
            model=cfg.kind.value,
            entry_type=DeviceEntryType.SERVICE,
            via_device=(DOMAIN, manager.entry.entry_id),
        )
