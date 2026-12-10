"""Calendar of past and upcoming occurrences per person."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import RitualsConfigEntry
from .const import DEFAULT_EVENT_MINUTES
from .engine.model import Occurrence, QuotaPeriod
from .entity import PersonEntity, person_slug
from .manager import RitualsManager

MAX_RANGE_DAYS = 400


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RitualsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar."""
    async_add_entities([RitualsCalendar(entry.runtime_data)])


class RitualsCalendar(PersonEntity, CalendarEntity):
    """Occurrences as events."""

    _attr_name = None
    _attr_translation_key = "calendar"

    def __init__(self, manager: RitualsManager) -> None:
        """Initialize."""
        super().__init__(manager, "calendar")
        self.entity_id = f"calendar.rituals_{person_slug(manager)}"

    def _event(self, occ: Occurrence) -> CalendarEvent:
        cfg = self.manager.rituals[occ.ritual_id]
        if occ.quota:
            return CalendarEvent(
                start=occ.day,
                end=occ.day + timedelta(days=7 if occ.quota is QuotaPeriod.WEEK else 1),
                summary=f"{cfg.name} ({occ.count}/{occ.target})",
                description=occ.state.value,
                uid=occ.id,
            )
        start = occ.effective_due
        minutes = cfg.duration or DEFAULT_EVENT_MINUTES
        return CalendarEvent(
            start=start,
            end=start + timedelta(minutes=minutes),
            summary=cfg.name,
            description=occ.state.value,
            uid=occ.id,
        )

    @property
    def event(self) -> CalendarEvent | None:
        """Next open timed occurrence (current one included)."""
        now = dt_util.now()
        for occ in sorted(
            (o for o in self.manager.between(now.date(), now.date() + timedelta(days=7))
             if not o.quota and o.is_open),
            key=lambda o: o.effective_due,
        ):
            event = self._event(occ)
            if event.end_datetime_local > now:
                return event
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events in a range."""
        start = dt_util.as_local(start_date).date()
        end = min(dt_util.as_local(end_date).date(), start + timedelta(days=MAX_RANGE_DAYS))
        events = [self._event(o) for o in self.manager.between(start, end)]
        return [
            e for e in events
            if e.end_datetime_local > start_date and e.start_datetime_local < end_date
        ]
