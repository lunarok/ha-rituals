"""Per-person runtime: rituals, stored records and occurrence actions."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_DOSE,
    CONF_DURATION,
    CONF_GROUP_WINDOW,
    CONF_HINT_TIME,
    CONF_INSTRUCTIONS,
    CONF_KIND,
    CONF_LINK,
    CONF_NAME,
    CONF_PERSON,
    CONF_PROFILE,
    CONF_RETENTION_DAYS,
    CONF_RHYTHM,
    CONF_TARGET,
    CONF_TIMES,
    CONF_TRACK,
    CONF_WEEKDAYS,
    DEFAULT_GROUP_WINDOW,
    DEFAULT_PROFILE,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    STORAGE_VERSION,
    SUBENTRY_RITUAL,
)
from .engine import schedule
from .engine.model import (
    WEEKDAYS,
    Occurrence,
    Rhythm,
    RhythmKind,
    Ritual,
    RitualKind,
)

_LOGGER = logging.getLogger(__name__)
SAVE_DELAY = 5


def parse_time(value: str) -> time:
    """Parse ``H:MM``, ``HH:MM`` or ``HH:MM:SS`` (also ``8h30``)."""
    parts = value.strip().lower().replace("h", ":").rstrip(":").split(":")
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"Invalid time: {value}")
    return time(*(int(p) for p in parts))


@dataclass(slots=True)
class RitualConfig:
    """A ritual subentry, parsed."""

    subentry_id: str
    name: str
    kind: RitualKind
    rhythm: Rhythm
    profile: str
    track: bool = True
    dose: str | None = None
    instructions: str | None = None
    duration: int | None = None  # minutes
    link: str | None = None

    @classmethod
    def from_subentry(cls, subentry: ConfigSubentry) -> RitualConfig:
        """Build from subentry data."""
        data = subentry.data
        rhythm_kind = RhythmKind(data[CONF_RHYTHM])
        hint = data.get(CONF_HINT_TIME)
        return cls(
            subentry_id=subentry.subentry_id,
            name=data[CONF_NAME],
            kind=RitualKind(data[CONF_KIND]),
            rhythm=Rhythm(
                kind=rhythm_kind,
                times=tuple(parse_time(t) for t in data.get(CONF_TIMES, [])),
                weekdays=frozenset(
                    WEEKDAYS.index(d) for d in data.get(CONF_WEEKDAYS, [])
                ),
                target=int(data.get(CONF_TARGET) or 0),
                hint_time=parse_time(hint) if hint else None,
            ),
            profile=data.get(CONF_PROFILE, DEFAULT_PROFILE),
            track=data.get(CONF_TRACK, True),
            dose=data.get(CONF_DOSE) or None,
            instructions=data.get(CONF_INSTRUCTIONS) or None,
            duration=int(data[CONF_DURATION]) if data.get(CONF_DURATION) else None,
            link=data.get(CONF_LINK) or None,
        )


class RitualsManager:
    """Owns the rituals and the occurrence history of one person."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize."""
        self.hass = hass
        self.entry = entry
        self.person_entity_id: str = entry.data[CONF_PERSON]
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        self._data: dict[str, Any] = {"records": {}, "enabled": {}}
        self._listeners: list[Callable[[], None]] = []
        self._unsub_timer: CALLBACK_TYPE | None = None
        self.rituals: dict[str, RitualConfig] = {
            sub.subentry_id: RitualConfig.from_subentry(sub)
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_RITUAL
        }

    # -- lifecycle ----------------------------------------------------------

    async def async_load(self) -> None:
        """Load stored data and start the refresh timer."""
        if stored := await self._store.async_load():
            self._data = {"records": {}, "enabled": {}, **stored}
        self._purge()
        self._schedule_refresh()

    async def async_unload(self) -> None:
        """Stop timers and flush storage."""
        if self._unsub_timer:
            self._unsub_timer()
            self._unsub_timer = None
        await self._store.async_save(self._data)

    def _purge(self) -> None:
        keep_days = int(self.entry.options.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS))
        limit = dt_util.now().date() - timedelta(days=keep_days)
        records: dict[str, Any] = self._data["records"]
        for occ_id in list(records):
            ritual_id = occ_id.split(":", 1)[0]
            day = self._day_of(occ_id)
            if ritual_id not in self.rituals or (day and day < limit):
                records.pop(occ_id)
        enabled: dict[str, bool] = self._data["enabled"]
        for ritual_id in list(enabled):
            if ritual_id not in self.rituals:
                enabled.pop(ritual_id)

    # -- listeners ----------------------------------------------------------

    @callback
    def async_add_listener(self, update: Callable[[], None]) -> CALLBACK_TYPE:
        """Register an entity update callback."""
        self._listeners.append(update)

        @callback
        def remove() -> None:
            self._listeners.remove(update)

        return remove

    @callback
    def _notify_listeners(self) -> None:
        for update in list(self._listeners):
            update()

    @callback
    def _schedule_refresh(self) -> None:
        """Wake up at the next due time or at midnight, whichever is first."""
        if self._unsub_timer:
            self._unsub_timer()
        now = dt_util.now()
        tomorrow = dt_util.start_of_local_day(now.date() + timedelta(days=1))
        candidates = [tomorrow + timedelta(seconds=1)]
        candidates += [o.effective_due for o in self.today() if o.effective_due > now]
        self._unsub_timer = async_track_point_in_time(
            self.hass, self._handle_timer, min(candidates)
        )

    @callback
    def _handle_timer(self, _now: datetime) -> None:
        self._unsub_timer = None
        self._notify_listeners()
        self._schedule_refresh()

    # -- queries ------------------------------------------------------------

    @property
    def records(self) -> dict[str, Any]:
        """Stored occurrence records."""
        return self._data["records"]

    @property
    def group_window(self) -> timedelta:
        """Notification grouping window."""
        return timedelta(
            minutes=int(self.entry.options.get(CONF_GROUP_WINDOW, DEFAULT_GROUP_WINDOW))
        )

    def is_enabled(self, ritual_id: str) -> bool:
        """Return True if the ritual is active (not paused)."""
        return self._data["enabled"].get(ritual_id, True)

    def engine_ritual(self, ritual_id: str) -> Ritual:
        """Engine view of one ritual."""
        cfg = self.rituals[ritual_id]
        return Ritual(
            id=ritual_id,
            name=cfg.name,
            kind=cfg.kind,
            rhythm=cfg.rhythm,
            profile=cfg.profile,
            enabled=self.is_enabled(ritual_id),
            track=cfg.track,
        )

    def engine_rituals(self) -> list[Ritual]:
        """Engine view of all rituals."""
        return [self.engine_ritual(rid) for rid in self.rituals]

    def today(self) -> list[Occurrence]:
        """Today's occurrences: timed ones and the quotas relevant today."""
        now = dt_util.now()
        today = now.date()
        return [
            occ
            for occ in schedule.occurrences_for_day(
                self.engine_rituals(), self.records, today, now
            )
            if not occ.quota or schedule.quota_needs_today(occ, today)
            or today in occ.days_done
        ]

    def between(self, start: date, end: date) -> Iterable[Occurrence]:
        """Occurrences in a date range (calendar)."""
        return schedule.occurrences_between(
            self.engine_rituals(), self.records, start, end, dt_util.now()
        )

    def week(self) -> list[Occurrence]:
        """Occurrences of the current week up to today."""
        today = dt_util.now().date()
        return list(self.between(schedule.week_start(today), today))

    def streak(self, ritual_id: str) -> int:
        """Current streak of one ritual."""
        return schedule.streak(self.engine_ritual(ritual_id), self.records, dt_util.now())

    def next_due(self, ritual_id: str) -> datetime | None:
        """Next due time of one ritual."""
        return schedule.next_due(self.engine_ritual(ritual_id), self.records, dt_util.now())

    @staticmethod
    def _day_of(occ_id: str) -> date | None:
        key = occ_id.split(":", 1)[-1]
        try:
            if "-W" in key:
                year, week = key.split("-W")
                return date.fromisocalendar(int(year), int(week), 1)
            return date.fromisoformat(key.split("T")[0])
        except ValueError:
            return None

    def find(self, occ_id: str) -> Occurrence:
        """Return an occurrence by id."""
        ritual_id = occ_id.split(":", 1)[0]
        day = self._day_of(occ_id)
        if ritual_id not in self.rituals or day is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_occurrence",
                translation_placeholders={"occurrence": occ_id},
            )
        now = dt_util.now()
        ritual = self.engine_ritual(ritual_id)
        if "-W" in occ_id:
            # Express the quota "as of" today if we are in that week.
            today = now.date()
            if schedule.week_start(today) == day:
                day = today
        for occ in schedule.occurrences_for_day([ritual], self.records, day, now):
            if occ.id == occ_id:
                return occ
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unknown_occurrence",
            translation_placeholders={"occurrence": occ_id},
        )

    def current_for_ritual(self, ritual_id: str) -> Occurrence | None:
        """The occurrence a 'done' on this ritual should apply to."""
        now = dt_util.now()
        open_today = [o for o in self.today() if o.ritual_id == ritual_id and o.is_open]
        due = [o for o in open_today if o.effective_due <= now + self.group_window]
        if due:
            return due[0]
        return open_today[0] if open_today else None

    def due_now(self) -> list[Occurrence]:
        """Open occurrences due now (what a grouped notification lists)."""
        horizon = dt_util.now() + self.group_window
        return [o for o in self.today() if o.is_open and o.effective_due <= horizon]

    # -- actions ------------------------------------------------------------

    def _write(self, occ: Occurrence, record: dict[str, Any] | None) -> None:
        if record is None:
            self.records.pop(occ.id, None)
        else:
            self.records[occ.id] = record
        self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
        self._notify_listeners()
        self._schedule_refresh()

    @callback
    def async_complete(self, occ_id: str, *, partial: bool = False,
                       detail: dict | None = None) -> None:
        """Mark an occurrence done."""
        occ = self.find(occ_id)
        self._write(occ, schedule.complete(occ, dt_util.now(), partial=partial,
                                           detail=detail))

    @callback
    def async_reopen(self, occ_id: str) -> None:
        """Undo a completion."""
        occ = self.find(occ_id)
        self._write(occ, schedule.reopen(occ, dt_util.now()))

    @callback
    def async_skip(self, occ_id: str) -> None:
        """Skip an occurrence."""
        occ = self.find(occ_id)
        self._write(occ, schedule.skip(occ, dt_util.now()))

    @callback
    def async_snooze(self, occ_id: str, minutes: int) -> None:
        """Snooze an occurrence."""
        occ = self.find(occ_id)
        self._write(occ, schedule.snooze(occ, dt_util.now(), minutes))

    @callback
    def async_set_enabled(self, ritual_id: str, enabled: bool) -> None:
        """Pause or resume a ritual."""
        self._data["enabled"][ritual_id] = enabled
        self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
        self._notify_listeners()
        self._schedule_refresh()
