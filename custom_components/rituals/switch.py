"""Pause or resume a ritual."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RitualsConfigEntry
from .entity import RitualEntity
from .manager import RitualsManager


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RitualsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up switches."""
    manager = entry.runtime_data
    for ritual_id in manager.rituals:
        async_add_entities(
            [RitualEnabledSwitch(manager, ritual_id)], config_subentry_id=ritual_id
        )


class RitualEnabledSwitch(RitualEntity, SwitchEntity):
    """On = active, off = paused (no occurrence, no reminder)."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "enabled"

    def __init__(self, manager: RitualsManager, ritual_id: str) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, "enabled")

    @property
    def is_on(self) -> bool:
        """Active?"""
        return self.manager.is_enabled(self.ritual_id)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Resume."""
        self.manager.async_set_enabled(self.ritual_id, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Pause."""
        self.manager.async_set_enabled(self.ritual_id, False)
