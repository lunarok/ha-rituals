"""Per-person runtime: rituals, stored records and occurrence actions."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from datetime import date, datetime, time, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import (
    async_track_point_in_time,
    async_track_state_change_event,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_ANCHOR_ATTRIBUTE,
    CONF_ANCHOR_ENTITY,
    CONF_ANCHOR_FALLBACK,
    CONF_ANCHOR_OFFSET,
    CONF_ASSIST,
    CONF_CREATED_AT,
    CONF_DOSE,
    CONF_DURATION,
    CONF_ESCALATE,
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
    CONF_STOCK_ALERT_DAYS,
    CONF_STOCK_PER_TAKE,
    CONF_STOCK_UNIT,
    CONF_TARGET,
    CONF_TIMES,
    CONF_TRACK,
    CONF_WEEKDAYS,
    DEFAULT_GROUP_WINDOW,
    DEFAULT_PROFILE,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    EVENT_STOCK_LOW,
    STORAGE_VERSION,
    SUBENTRY_RITUAL,
)
from .engine import program as prog
from .engine import schedule
from .engine import stock as stock_engine
from .engine.levels import level_names
from .engine.model import (
    CLOSED_OK_STATES,
    WEEKDAYS,
    Occurrence,
    OccurrenceState,
    QuotaPeriod,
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


@dataclass(frozen=True, slots=True)
class Anchor:
    """A time taken from an entity holding a timestamp, plus an offset."""

    entity_id: str
    attribute: str | None = None
    offset: int = 0  # minutes, may be negative
    fallback: time | None = None  # used when the entity has no timestamp

    def resolve(self, hass: HomeAssistant) -> tuple[time | None, bool]:
        """Local time of day of the anchor, and whether it is the fallback."""
        state = hass.states.get(self.entity_id)
        value: Any = None
        if state is not None:
            value = state.attributes.get(self.attribute) if self.attribute else state.state
        moment = value if isinstance(value, datetime) else (
            dt_util.parse_datetime(value) if isinstance(value, str) else None)
        if moment is None or moment.tzinfo is None:
            return self.fallback, True
        local = dt_util.as_local(moment + timedelta(minutes=self.offset))
        return local.time().replace(second=0, microsecond=0, tzinfo=None), False


@dataclass(slots=True)
class RitualConfig:
    """A ritual subentry, parsed."""

    subentry_id: str
    name: str
    kind: RitualKind
    rhythm: Rhythm
    profile: str
    track: bool = True
    assist: bool = True  # reachable by Assist and AI agents
    dose: str | None = None
    instructions: str | None = None
    duration: int | None = None  # minutes
    link: str | None = None
    created_at: datetime | None = None
    escalate: bool = False
    anchors: list[Anchor] = field(default_factory=list)
    stock_per_take: float | None = None  # intake: None = stock not followed
    stock_unit: str | None = None
    stock_alert_days: int = stock_engine.DEFAULT_ALERT_DAYS

    @property
    def has_stock(self) -> bool:
        """An intake whose stock is followed."""
        return self.kind is RitualKind.INTAKE and bool(self.stock_per_take)

    @property
    def is_marker(self) -> bool:
        """Untracked and never notified: a plain landmark in the calendar."""
        return not self.track and self.profile == "none"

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
            assist=data.get(CONF_ASSIST, True),
            dose=data.get(CONF_DOSE) or None,
            instructions=data.get(CONF_INSTRUCTIONS) or None,
            duration=int(data[CONF_DURATION]) if data.get(CONF_DURATION) else None,
            link=data.get(CONF_LINK) or None,
            created_at=dt_util.parse_datetime(data[CONF_CREATED_AT])
            if data.get(CONF_CREATED_AT) else None,
            escalate=bool(data.get(CONF_ESCALATE, False)),
            anchors=[
                Anchor(
                    entity_id=data[CONF_ANCHOR_ENTITY],
                    attribute=data.get(CONF_ANCHOR_ATTRIBUTE) or None,
                    offset=int(data.get(CONF_ANCHOR_OFFSET) or 0),
                    fallback=parse_time(data[CONF_ANCHOR_FALLBACK])
                    if data.get(CONF_ANCHOR_FALLBACK) else None,
                )
            ] if data.get(CONF_ANCHOR_ENTITY) else [],
            stock_per_take=float(data[CONF_STOCK_PER_TAKE])
            if data.get(CONF_STOCK_PER_TAKE) else None,
            stock_unit=data.get(CONF_STOCK_UNIT) or None,
            stock_alert_days=int(data.get(CONF_STOCK_ALERT_DAYS)
                                 or stock_engine.DEFAULT_ALERT_DAYS),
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
        self._data: dict[str, Any] = {
            "records": {}, "enabled": {}, "started": {}, "pauses": {},
            "stock": {}}
        # Programs and session history: never purged.
        self._programs_store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}.programs"
        )
        self._programs: dict[str, Any] = {"programs": {}, "exercises": {}}
        self._listeners: list[Callable[[], None]] = []
        self._unsub_timer: CALLBACK_TYPE | None = None
        self._unsub_anchors: CALLBACK_TYPE | None = None
        self.rituals: dict[str, RitualConfig] = {
            sub.subentry_id: RitualConfig.from_subentry(sub)
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_RITUAL
        }

    # -- lifecycle ----------------------------------------------------------

    async def async_load(self) -> None:
        """Load stored data and start the refresh timer."""
        if stored := await self._store.async_load():
            self._data = {"records": {}, "enabled": {}, "started": {}, "pauses": {},
                          "stock": {}, **stored}
        self._migrate_start()
        if stored := await self._programs_store.async_load():
            self._programs = {"programs": {}, "exercises": {}, **stored}
        self._purge()
        self._schedule_refresh()
        anchors = sorted({a.entity_id for c in self.rituals.values() for a in c.anchors})
        if anchors:
            self._unsub_anchors = async_track_state_change_event(
                self.hass, anchors, self._handle_anchor_change
            )

    @callback
    def _handle_anchor_change(self, _event: Any) -> None:
        """An anchor moved: recompute times, reminders and entities."""
        self._notify_listeners()
        self._schedule_refresh()

    async def async_unload(self) -> None:
        """Stop timers and flush storage."""
        if self._unsub_timer:
            self._unsub_timer()
            self._unsub_timer = None
        if self._unsub_anchors:
            self._unsub_anchors()
            self._unsub_anchors = None
        await self._store.async_save(self._data)
        await self._programs_store.async_save(self._programs)

    def _migrate_start(self) -> None:
        """Give every ritual a start (and an open pause if paused).

        Rituals created before 0.1.0-beta.5 have no ``created_at``: they start
        at their earliest stored completion, else now, so that their past
        does not come back as missed.
        """
        now = dt_util.now()
        started: dict[str, str] = self._data["started"]
        pauses: dict[str, list] = self._data["pauses"]
        before = (dict(started), {k: len(v) for k, v in pauses.items()})
        for rid, cfg in self.rituals.items():
            if cfg.created_at is None and rid not in started:
                done = [
                    moment
                    for occ_id, record in self.records.items()
                    if occ_id.split(":", 1)[0] == rid
                    and (moment := dt_util.parse_datetime(record.get("done_at") or ""))
                ]
                started[rid] = min([*done, now]).isoformat()
            if not self.is_enabled(rid) and not (pauses.get(rid) and pauses[rid][-1][1] is None):
                pauses.setdefault(rid, []).append([now.isoformat(), None])
        if before != (started, {k: len(v) for k, v in pauses.items()}):
            # Keep the migrated start: recomputing it later would hide a day.
            self._store.async_delay_save(lambda: self._data, SAVE_DELAY)

    def start_of(self, ritual_id: str) -> datetime | None:
        """When the ritual began to exist."""
        cfg = self.rituals[ritual_id]
        if cfg.created_at is not None:
            return cfg.created_at
        started = self._data["started"].get(ritual_id)
        return dt_util.parse_datetime(started) if started else None

    def pauses_of(self, ritual_id: str) -> tuple[tuple[datetime, datetime | None], ...]:
        """Pause periods of a ritual."""
        result = []
        for begin, end in self._data["pauses"].get(ritual_id, []):
            begin_dt = dt_util.parse_datetime(begin)
            if begin_dt is None:
                continue
            result.append((begin_dt, dt_util.parse_datetime(end) if end else None))
        return tuple(result)

    def anchor_times(self, ritual_id: str) -> tuple[time | None, ...]:
        """Today's times of the anchors of a ritual."""
        return tuple(a.resolve(self.hass)[0] for a in self.rituals[ritual_id].anchors)

    def anchor_status(self, ritual_id: str) -> list[dict[str, Any]]:
        """Anchors with their computed time, for attributes."""
        result = []
        for anchor in self.rituals[ritual_id].anchors:
            at, fallback = anchor.resolve(self.hass)
            result.append({
                "entity_id": anchor.entity_id,
                "offset": anchor.offset,
                "time": at.isoformat(timespec="minutes") if at else None,
                "fallback": fallback,
            })
        return result

    def _purge(self) -> None:
        keep_days = int(self.entry.options.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS))
        limit = dt_util.now().date() - timedelta(days=keep_days)
        records: dict[str, Any] = self._data["records"]
        for occ_id in list(records):
            ritual_id = occ_id.split(":", 1)[0]
            day = self._day_of(occ_id)
            if ritual_id not in self.rituals or (day and day < limit):
                records.pop(occ_id)
        for key in ("enabled", "started", "pauses", "stock"):
            stored: dict[str, Any] = self._data[key]
            for ritual_id in list(stored):
                if ritual_id not in self.rituals:
                    stored.pop(ritual_id)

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
        rhythm = cfg.rhythm
        if cfg.anchors:
            rhythm = replace(rhythm, anchors=self.anchor_times(ritual_id))
        return Ritual(
            id=ritual_id,
            name=cfg.name,
            kind=cfg.kind,
            rhythm=rhythm,
            profile=cfg.profile,
            enabled=self.is_enabled(ritual_id),
            track=cfg.track,
            start=self.start_of(ritual_id),
            pauses=self.pauses_of(ritual_id),
            escalate=cfg.escalate,
        )

    def engine_rituals(self) -> list[Ritual]:
        """Engine view of all rituals."""
        return [self.engine_ritual(rid) for rid in self.rituals]

    def today(self) -> list[Occurrence]:
        """Today's occurrences: timed ones and the quotas relevant today."""
        return self.day(dt_util.now().date())

    def day(self, day: date) -> list[Occurrence]:
        """Occurrences of one day (today, tomorrow): timed ones and the quotas
        relevant that day."""
        now = dt_util.now()
        return [
            occ
            for occ in schedule.occurrences_for_day(
                self.engine_rituals(), self.records, day, now
            )
            if not occ.quota or schedule.quota_needs_today(occ, day)
            or day in occ.days_done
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

    def report(self, start: date, end: date) -> dict[str, Any]:
        """Per-ritual counts and session summaries of a period (weekly report).

        Untracked rituals are left out. Occurrences after now are not due yet.
        """
        now = dt_util.now()
        occs = [o for o in self.between(start, end) if o.tracked]
        rituals: dict[str, dict[str, Any]] = {}
        for occ in occs:
            cfg = self.rituals[occ.ritual_id]
            row = rituals.setdefault(occ.ritual_id, {
                "name": cfg.name, "kind": cfg.kind.value,
                "done": 0, "due": 0, "skipped": 0, "missed": 0,
                "streak": self.streak(occ.ritual_id),
            })
            if occ.quota is QuotaPeriod.WEEK:
                row["quota"] = True
                row["done"] += min(occ.count, occ.target)
                row["due"] += occ.target
                row["skipped"] += len(occ.days_skipped)
                row["missed"] += max(0, occ.target - occ.count) * (
                    occ.state is OccurrenceState.MISSED)
                continue
            if occ.lenient and occ.state not in CLOSED_OK_STATES and not (
                    occ.quota and occ.count >= occ.target):
                continue
            if occ.quota is QuotaPeriod.DAY:
                if occ.day > now.date():
                    continue
                row["done"] += min(occ.count, occ.target)
                row["due"] += occ.target
            else:
                if occ.due > now:
                    continue
                row["done"] += occ.state in CLOSED_OK_STATES
                row["due"] += 1
            row["skipped"] += occ.state is OccurrenceState.SKIPPED
            row["missed"] += occ.state is OccurrenceState.MISSED
        sessions = []
        for occ in occs:
            if self.rituals[occ.ritual_id].kind is not RitualKind.SESSION:
                continue
            logged = (occ.detail or {}).get("exercises")
            if not logged:
                continue
            program = self.program(occ.ritual_id) or {}
            at_top = 0
            pending = 0
            for exercise_id, reps in logged.items():
                exercise = prog.find_exercise(program, exercise_id)
                if exercise:
                    exercise = prog.current_exercise(exercise, self._programs["exercises"].get(
                        occ.ritual_id, {}).get(exercise_id))
                if exercise and reps and min(reps) >= exercise["reps"]["max"]:
                    at_top += 1
            for exercise in prog.exercises(program):
                state = self._programs["exercises"].get(occ.ritual_id, {}).get(exercise["id"])
                pending += bool(state and state.get("proposal"))
            sessions.append({
                "ritual": self.rituals[occ.ritual_id].name,
                "date": occ.day.isoformat(),
                "state": occ.state.value,
                "exercises_at_top": at_top,
                "progressions_pending": pending,
            })
        return {
            "rituals": list(rituals.values()),
            "sessions": sessions,
            "period_start": start.isoformat(),
            "period_end": end.isoformat(),
        }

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
            return date.fromisoformat(key.split("T")[0].split(":")[0])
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
        self._consume(occ)

    @callback
    def async_reopen(self, occ_id: str) -> None:
        """Undo a completion."""
        occ = self.find(occ_id)
        self._write(occ, schedule.reopen(occ, dt_util.now()))
        self._consume(occ)

    # -- stock of intakes ---------------------------------------------------

    def stock(self, ritual_id: str) -> dict[str, Any] | None:
        """Stock status of an intake (None if its stock is not followed)."""
        cfg = self.rituals[ritual_id]
        if not cfg.has_stock:
            return None
        per_day = stock_engine.takes_per_day(cfg.rhythm, len(cfg.anchors))
        return {
            **stock_engine.status(self._data["stock"].get(ritual_id),
                                  cfg.stock_per_take or 0, per_day, cfg.stock_alert_days),
            "unit": cfg.stock_unit,
        }

    def _consume(self, before: Occurrence) -> None:
        """Take from (or give back to) the stock what a done / undo changed."""
        cfg = self.rituals[before.ritual_id]
        state = self._data["stock"].get(before.ritual_id)
        if not cfg.has_stock or state is None:
            return
        delta = stock_engine.takes(self.find(before.id)) - stock_engine.takes(before)
        if not delta:
            return
        was_low = (self.stock(before.ritual_id) or {}).get("low")
        state["quantity"] = round(float(state["quantity"]) - delta * (cfg.stock_per_take or 0), 3)
        self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
        self._notify_listeners()
        status = self.stock(before.ritual_id) or {}
        if status.get("low") and not was_low:
            self.hass.bus.async_fire(EVENT_STOCK_LOW, {
                "config_entry_id": self.entry.entry_id,
                "person": self.person_entity_id,
                "ritual_id": before.ritual_id,
                "ritual": cfg.name,
                "quantity": status["quantity"],
                "unit": cfg.stock_unit,
                "days_left": status["days_left"],
            })

    @callback
    def async_restock(self, ritual_id: str, quantity: float, mode: str = "add") -> None:
        """Add to the stock (a new box) or set it (a count)."""
        cfg = self.rituals.get(ritual_id)
        if cfg is None:
            raise ServiceValidationError(translation_domain=DOMAIN,
                                         translation_key="unknown_ritual")
        if not cfg.has_stock:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="no_stock",
                translation_placeholders={"ritual": cfg.name},
            )
        stocks: dict[str, Any] = self._data["stock"]
        current = float((stocks.get(ritual_id) or {}).get("quantity") or 0)
        value = current + quantity if mode == "add" else quantity
        stocks[ritual_id] = {"quantity": round(max(0.0, value), 3),
                             "since": dt_util.now().date().isoformat()}
        self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
        self._notify_listeners()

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
        """Pause or resume a ritual: the paused period never counts as missed."""
        if enabled == self.is_enabled(ritual_id):
            return
        now = dt_util.now().isoformat()
        pauses = self._data["pauses"].setdefault(ritual_id, [])
        if enabled:
            if pauses and pauses[-1][1] is None:
                pauses[-1][1] = now
        else:
            pauses.append([now, None])
        self._data["enabled"][ritual_id] = enabled
        self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
        self._notify_listeners()
        self._schedule_refresh()

    # -- workout sessions ---------------------------------------------------

    def _session_ritual(self, ritual_id: str) -> RitualConfig:
        cfg = self.rituals.get(ritual_id)
        if cfg is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="unknown_ritual"
            )
        if cfg.kind is not RitualKind.SESSION:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_a_session",
                translation_placeholders={"ritual": cfg.name},
            )
        return cfg

    def program(self, ritual_id: str) -> dict[str, Any] | None:
        """Program of a session ritual, if imported."""
        return self._programs["programs"].get(ritual_id)

    def _require_program(self, ritual_id: str) -> dict[str, Any]:
        cfg = self._session_ritual(ritual_id)
        if (program := self.program(ritual_id)) is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_program",
                translation_placeholders={"ritual": cfg.name},
            )
        return program

    def _require_exercise(self, ritual_id: str, exercise_id: str) -> dict[str, Any]:
        exercise = prog.find_exercise(self._require_program(ritual_id), exercise_id)
        if exercise is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_exercise",
                translation_placeholders={"exercise": exercise_id},
            )
        return exercise

    def exercise_state(self, ritual_id: str, exercise_id: str) -> dict[str, Any]:
        """State of an exercise (created on first use)."""
        exercise = self._require_exercise(ritual_id, exercise_id)
        states = self._programs["exercises"].setdefault(ritual_id, {})
        if exercise_id not in states:
            states[exercise_id] = prog.initial_state(exercise, dt_util.now().date())
        return states[exercise_id]

    def _save_programs(self) -> None:
        self._programs_store.async_delay_save(lambda: self._programs, SAVE_DELAY)
        self._notify_listeners()

    @callback
    def check_program(self, ritual_id: str, data: Any) -> dict[str, Any]:
        """Validate a program against the stored one, without saving anything.

        Errors carry the path of the field; warnings tell what the change does
        to the history and the current loads (see ``program.change_warnings``).
        """
        self._session_ritual(ritual_id)
        try:
            program = prog.validate_program(data)
        except prog.ProgramError as err:
            return {"valid": False, "errors": [e.as_dict() for e in err.errors],
                    "warnings": []}
        states = self._programs["exercises"].get(ritual_id, {})
        return {
            "valid": True,
            "errors": [],
            "warnings": prog.change_warnings(self.program(ritual_id), program, states),
        }

    def async_import_program(self, ritual_id: str, data: Any) -> dict[str, Any]:
        """Validate and store a program; keep the state of known exercises."""
        self._session_ritual(ritual_id)
        try:
            program = prog.validate_program(data)
        except prog.ProgramError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_program",
                translation_placeholders={"errors": "; ".join(err.errors)},
            ) from err
        self._programs["programs"][ritual_id] = program
        for exercise in prog.exercises(program):
            self.exercise_state(ritual_id, exercise["id"])
        self._save_programs()
        return program

    @callback
    def async_log_session(
        self,
        ritual_id: str,
        logged: list[dict[str, Any]],
        occurrence_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Record a session, complete its occurrence, return new proposals."""
        program = self._require_program(ritual_id)
        today = dt_util.now().date()
        proposals: list[dict[str, Any]] = []
        by_id: dict[str, list[int]] = {}
        for item in logged:
            exercise = self._require_exercise(ritual_id, item["exercise"])
            state = self.exercise_state(ritual_id, exercise["id"])
            reps = item["reps"]
            by_id[exercise["id"]] = prog.normalize_reps(reps)[0]
            if new := prog.record_session(exercise, state, today, reps, item.get("load")):
                proposals.append({"exercise": exercise["id"], "name": exercise["name"], **new})
        occ = (
            self.find(occurrence_id)
            if occurrence_id
            else self.current_for_ritual(ritual_id)
        )
        if occ is not None and occ.is_open:
            self.records[occ.id] = schedule.complete(
                occ, dt_util.now(), partial=prog.is_partial(program, by_id),
                detail={"exercises": by_id},
            )
            self._store.async_delay_save(lambda: self._data, SAVE_DELAY)
            self._schedule_refresh()
        self._save_programs()
        return proposals

    @callback
    def async_decide(self, ritual_id: str, exercise_id: str, accept: bool) -> dict | None:
        """Accept or refuse the pending proposal of an exercise."""
        state = self.exercise_state(ritual_id, exercise_id)
        decided = prog.decide(state, dt_util.now().date(), accept)
        if decided is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_proposal",
                translation_placeholders={"exercise": exercise_id},
            )
        self._save_programs()
        return decided

    @callback
    def async_set_load(self, ritual_id: str, exercise_id: str, load: Any,
                       since: date | None = None) -> None:
        """Set the current load of an exercise by hand."""
        exercise = self._require_exercise(ritual_id, exercise_id)
        spec = exercise["load"]
        if spec["type"] == "level" and load not in level_names(spec):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_load",
                translation_placeholders={"exercise": exercise_id},
            )
        if spec["type"] in ("weight", "time"):
            try:
                load = float(load) if spec["type"] == "weight" else int(load)
            except (TypeError, ValueError) as err:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="invalid_load",
                    translation_placeholders={"exercise": exercise_id},
                ) from err
        prog.set_load(self.exercise_state(ritual_id, exercise_id),
                      dt_util.now().date(), load, since)
        self._save_programs()

    def export(self) -> dict[str, Any]:
        """Programs, exercise histories and occurrence records."""
        names = {rid: cfg.name for rid, cfg in self.rituals.items()}
        return {
            "person": self.person_entity_id,
            "rituals": names,
            "programs": self._programs["programs"],
            "exercises": self._programs["exercises"],
            "occurrences": self.records,
            "stock": {rid: status for rid in self.rituals
                      if (status := self.stock(rid)) is not None},
        }
