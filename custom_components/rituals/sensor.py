"""Completion rates per person, next due and streak per ritual."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import RitualsConfigEntry
from .engine import schedule
from .engine.model import CLOSED_OK_STATES, OccurrenceState, QuotaPeriod, RhythmKind
from .entity import PersonEntity, RitualEntity, person_slug
from .manager import RitualsManager


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RitualsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensors."""
    manager = entry.runtime_data
    async_add_entities([TodayRateSensor(manager), WeekRateSensor(manager)])
    for ritual_id in manager.rituals:
        entities: list[SensorEntity] = [NextDueSensor(manager, ritual_id)]
        if manager.rituals[ritual_id].track:
            entities.append(StreakSensor(manager, ritual_id))
        async_add_entities(entities, config_subentry_id=ritual_id)


class _RateSensor(PersonEntity, SensorEntity):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 0

    def __init__(self, manager: RitualsManager, key: str) -> None:
        super().__init__(manager, key)
        self._attr_translation_key = key
        self.entity_id = f"sensor.rituals_{person_slug(manager)}_{key}"

    def _name(self, ritual_id: str) -> str:
        return self.manager.rituals[ritual_id].name


class TodayRateSensor(_RateSensor):
    """Completion rate of the day."""

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        super().__init__(manager, "today")

    def _refresh(self) -> None:
        """Rate in percent and lists of names per state."""
        occs = [o for o in self.manager.today() if o.tracked]
        self._attr_native_value = schedule.completion_rate(occs, dt_util.now().date())
        self._attr_extra_state_attributes = {
            "pending": [self._name(o.ritual_id) for o in occs if o.is_open],
            "done": [self._name(o.ritual_id) for o in occs if o.state in CLOSED_OK_STATES],
            "skipped": [
                self._name(o.ritual_id) for o in occs
                if o.state is OccurrenceState.SKIPPED
            ],
            "total": len(occs),
        }


class WeekRateSensor(_RateSensor):
    """Completion rate of the current week so far."""

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        super().__init__(manager, "week")

    def _refresh(self) -> None:
        """Rate in percent, weekly quotas and missed occurrences."""
        occs = self.manager.week()
        self._attr_native_value = schedule.completion_rate(occs)
        self._attr_extra_state_attributes = {
            "quotas": {
                self._name(o.ritual_id): f"{o.count}/{o.target}"
                for o in occs
                if o.quota is QuotaPeriod.WEEK
            },
            "missed": len([o for o in occs if o.state is OccurrenceState.MISSED]),
        }


class NextDueSensor(RitualEntity, SensorEntity):
    """Next due time of a ritual."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_translation_key = "next_due"

    def __init__(self, manager: RitualsManager, ritual_id: str) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, "next_due")

    def _refresh(self) -> None:
        """Next due time."""
        self._attr_native_value = self.manager.next_due(self.ritual_id)


class StreakSensor(RitualEntity, SensorEntity):
    """Consecutive days (or weeks) completed."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "streak"

    def __init__(self, manager: RitualsManager, ritual_id: str) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, "streak")
        weekly = manager.rituals[ritual_id].rhythm.kind is RhythmKind.WEEKLY_QUOTA
        self._attr_native_unit_of_measurement = "wk" if weekly else "d"

    def _refresh(self) -> None:
        """Streak length."""
        self._attr_native_value = self.manager.streak(self.ritual_id)
