"""Completion rates per person, next due and streak per ritual."""

from __future__ import annotations

from datetime import timedelta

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
from .engine import program as prog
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
    async_add_entities([TodayRateSensor(manager), WeekRateSensor(manager),
                        LastWeekSensor(manager)])
    for ritual_id in manager.rituals:
        entities: list[SensorEntity] = [NextDueSensor(manager, ritual_id)]
        if manager.rituals[ritual_id].track:
            entities.append(StreakSensor(manager, ritual_id))
        if manager.rituals[ritual_id].has_stock:
            entities.append(StockSensor(manager, ritual_id))
        if program := manager.program(ritual_id):
            entities += [
                ExerciseSensor(manager, ritual_id, exercise)
                for exercise in prog.exercises(program)
            ]
        async_add_entities(entities, config_subentry_id=ritual_id)


class _RateSensor(PersonEntity, SensorEntity):
    # The report is for automations, not worth a copy in the history database.
    _unrecorded_attributes = frozenset({"rituals", "sessions"})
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
        today = dt_util.now().date()
        monday = schedule.week_start(today)
        self._attr_extra_state_attributes = {
            "quotas": {
                self._name(o.ritual_id): f"{o.count}/{o.target}"
                for o in occs
                if o.quota is QuotaPeriod.WEEK and o.tracked
            },
            "missed": len([o for o in occs if o.state is OccurrenceState.MISSED]),
            **self.manager.report(monday, monday + timedelta(days=6)),
        }


class LastWeekSensor(_RateSensor):
    """The previous week, frozen: for a report on Monday morning."""

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        super().__init__(manager, "last_week")

    def _refresh(self) -> None:
        """Rate of last week and the same report as the current week."""
        monday = schedule.week_start(dt_util.now().date()) - timedelta(days=7)
        sunday = monday + timedelta(days=6)
        occs = [o for o in self.manager.between(monday, sunday) if o.tracked]
        self._attr_native_value = schedule.completion_rate(occs)
        self._attr_extra_state_attributes = {
            "missed": len([o for o in occs if o.state is OccurrenceState.MISSED]),
            **self.manager.report(monday, sunday),
        }


class NextDueSensor(RitualEntity, SensorEntity):
    """Next due time of a ritual."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_translation_key = "next_due"

    def __init__(self, manager: RitualsManager, ritual_id: str) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, "next_due")

    def _refresh(self) -> None:
        """Next due time; anchors with their computed time, if any."""
        self._attr_native_value = self.manager.next_due(self.ritual_id)
        if self.manager.rituals[self.ritual_id].anchors:
            self._attr_extra_state_attributes = {
                "anchors": self.manager.anchor_status(self.ritual_id)}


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


class StockSensor(RitualEntity, SensorEntity):
    """Stock of an intake: quantity left, and the days it lasts."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "stock"

    def __init__(self, manager: RitualsManager, ritual_id: str) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, "stock")
        self._attr_native_unit_of_measurement = manager.rituals[ritual_id].stock_unit

    def _refresh(self) -> None:
        """Quantity (unknown until first entered), days left, low flag."""
        status = self.manager.stock(self.ritual_id) or {}
        self._attr_native_value = status.get("quantity")
        self._attr_extra_state_attributes = {
            key: status.get(key) for key in ("days_left", "low", "alert_days", "per_take", "since")
        }


class ExerciseSensor(RitualEntity, SensorEntity):
    """Current load of an exercise, with its progression status."""

    _attr_translation_key = "exercise"

    def __init__(self, manager: RitualsManager, ritual_id: str, exercise: dict) -> None:
        """Initialize."""
        super().__init__(manager, ritual_id, f"exercise_{exercise['id']}")
        self.exercise_id = exercise["id"]
        self._attr_translation_placeholders = {"exercise": exercise["name"]}
        load = exercise["load"]
        if load["type"] == "weight":
            self._attr_native_unit_of_measurement = load["unit"]
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif load["type"] == "time":
            self._attr_native_unit_of_measurement = "s"
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif load["type"] == "bodyweight":
            self._attr_native_unit_of_measurement = "reps"
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._kind = load["type"]

    def _refresh(self) -> None:
        """Load (or best reps of the last session for bodyweight)."""
        program = self.manager.program(self.ritual_id)
        exercise = prog.find_exercise(program, self.exercise_id) if program else None
        if exercise is None:
            self._attr_available = False
            return
        self._attr_available = True
        state = self.manager.exercise_state(self.ritual_id, self.exercise_id)
        exercise = prog.current_exercise(exercise, state)
        history = state.get("history", [])
        last = history[-1] if history else None
        if self._kind == "bodyweight":
            self._attr_native_value = max(last["reps"], default=None) if last else None
        else:
            self._attr_native_value = state.get("load")
        proposal = state.get("proposal")
        self._attr_extra_state_attributes = {
            "load": state.get("load"),
            "since": state.get("since"),
            "sets": exercise["sets"],
            "reps_min": exercise["reps"]["min"],
            "reps_max": exercise["reps"]["max"],
            "last_session": last["date"] if last else None,
            "last_reps": last["reps"] if last else None,
            "sessions_at_load": len(prog.sessions_at_current_load(state)),
            "progression_proposed": proposal is not None,
            "proposed_load": proposal["to"] if proposal else None,
        }
