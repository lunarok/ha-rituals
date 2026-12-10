"""Calendar of past and upcoming occurrences per person."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import RitualsConfigEntry
from .const import DEFAULT_EVENT_MINUTES
from .engine import program as prog
from .engine import schedule
from .engine.model import Occurrence, OccurrenceState, QuotaPeriod, RitualKind
from .engine.texts import calendar_texts, plain_text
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

    def _description(self, occ: Occurrence, status: str | None) -> str | None:
        """Dose, instructions, session summary, link, then the state line.

        Read by people, calendar apps and Assist: the ritual's own content
        first. Untracked rituals (reminders, landmarks) get no state line.
        """
        cfg = self.manager.rituals[occ.ritual_id]
        texts = calendar_texts(self.hass.config.language if self.hass else "en")
        lines = [cfg.dose, plain_text(cfg.instructions)]
        if cfg.kind is RitualKind.SESSION and (program := self.manager.program(occ.ritual_id)):
            lines.append(texts["session"].format(
                blocks=len(program.get("blocks", [])),
                exercises=len(list(prog.exercises(program))),
                minutes=prog.estimated_minutes(program),
            ))
        lines.append(cfg.link)
        if occ.tracked and status:
            lines.append(status)
        text = "\n".join(line.strip() for line in lines if line and line.strip())
        return text or None

    def _status(self, occ: Occurrence) -> str:
        texts = calendar_texts(self.hass.config.language if self.hass else "en")
        state = occ.state

        def hhmm(moment: datetime | None) -> str:
            return dt_util.as_local(moment).strftime("%H:%M") if moment else ""

        if occ.quota is QuotaPeriod.DAY and state in (OccurrenceState.PENDING,
                                                      OccurrenceState.SNOOZED):
            return texts["quota_day"].format(count=occ.count, target=occ.target)
        if state in (OccurrenceState.DONE, OccurrenceState.PARTIAL):
            if occ.quota is QuotaPeriod.DAY or not occ.done_at:
                return texts["done_day"]
            return texts[state.value].format(time=hhmm(occ.done_at))
        if state is OccurrenceState.SNOOZED:
            return texts["snoozed"].format(time=hhmm(occ.snoozed_until))
        return texts[state.value]

    def _events(self, occ: Occurrence) -> list[CalendarEvent]:
        cfg = self.manager.rituals[occ.ritual_id]
        minutes = cfg.duration or DEFAULT_EVENT_MINUTES
        if occ.quota is QuotaPeriod.WEEK:
            return self._weekly_events(occ, minutes)
        if occ.quota is QuotaPeriod.DAY:
            return [CalendarEvent(
                start=occ.day,
                end=occ.day + timedelta(days=1),
                summary=f"{cfg.name} ({occ.count}/{occ.target})",
                description=self._description(occ, self._status(occ)),
                uid=occ.id,
            )]
        start = occ.effective_due
        return [CalendarEvent(
            start=start,
            end=start + timedelta(minutes=minutes),
            summary=cfg.name,
            description=self._description(occ, self._status(occ)),
            uid=occ.id,
        )]

    def _weekly_events(self, occ: Occurrence, minutes: int) -> list[CalendarEvent]:
        """A weekly quota as one event per day, at its indicative time.

        Days it was done on, then today and the days left while the quota is
        not reached (as the panel proposes it). Past days without a session
        and days it was skipped stay empty, so the day views are not cluttered.
        """
        cfg = self.manager.rituals[occ.ritual_id]
        ritual = self.manager.engine_ritual(occ.ritual_id)
        texts = calendar_texts(self.hass.config.language if self.hass else "en")
        now = dt_util.now()
        hint = cfg.rhythm.hint_time or schedule.DEFAULT_HINT_TIME
        reached = occ.count >= occ.target
        events = []
        for offset in range(7):
            day = occ.day + timedelta(days=offset)
            if schedule.day_activity(ritual, day, now.tzinfo) == schedule.OFF:
                continue
            if day in occ.days_done:
                status = texts["done_day"]
            elif day < now.date() or reached or day in occ.days_skipped:
                continue
            else:
                status = texts["quota_week"].format(count=occ.count, target=occ.target)
            start = datetime.combine(day, hint, tzinfo=now.tzinfo)
            events.append(CalendarEvent(
                start=start,
                end=start + timedelta(minutes=minutes),
                summary=f"{cfg.name} ({occ.count}/{occ.target})",
                description=self._description(occ, status),
                uid=f"{occ.id}:{day.isoformat()}",
            ))
        return events

    @property
    def event(self) -> CalendarEvent | None:
        """Next open timed occurrence (current one included)."""
        now = dt_util.now()
        for occ in sorted(
            (o for o in self.manager.between(now.date(), now.date() + timedelta(days=7))
             if not o.quota and o.is_open),
            key=lambda o: o.effective_due,
        ):
            event = self._events(occ)[0]
            if event.end_datetime_local > now:
                return event
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events in a range."""
        start = dt_util.as_local(start_date).date()
        end = min(dt_util.as_local(end_date).date(), start + timedelta(days=MAX_RANGE_DAYS))
        events = [e for o in self.manager.between(start, end) for e in self._events(o)]
        return [
            e for e in events
            if e.end_datetime_local > start_date and e.start_datetime_local < end_date
        ]
