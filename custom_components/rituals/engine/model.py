"""Data model shared by the engine: rituals, rhythms and occurrences."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time
from enum import StrEnum

WEEKDAYS: tuple[str, ...] = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


class RitualKind(StrEnum):
    """What the ritual is."""

    INTAKE = "intake"
    SESSION = "session"
    ACTIVITY = "activity"


class RhythmKind(StrEnum):
    """When the ritual happens."""

    DAILY = "daily"  # every day, at one or more times
    WEEKDAYS = "weekdays"  # some days of the week, at one or more times
    WEEKLY_QUOTA = "weekly_quota"  # N times a week, flexible days
    DAILY_QUOTA = "daily_quota"  # N times a day, no fixed time


class QuotaPeriod(StrEnum):
    """Period of a quota occurrence."""

    DAY = "day"
    WEEK = "week"


class OccurrenceState(StrEnum):
    """Lifecycle of an occurrence."""

    PENDING = "pending"
    DONE = "done"
    PARTIAL = "partial"
    SNOOZED = "snoozed"
    SKIPPED = "skipped"
    MISSED = "missed"


OPEN_STATES = frozenset({OccurrenceState.PENDING, OccurrenceState.SNOOZED})
CLOSED_OK_STATES = frozenset({OccurrenceState.DONE, OccurrenceState.PARTIAL})


@dataclass(frozen=True, slots=True)
class Rhythm:
    """Schedule of a ritual."""

    kind: RhythmKind
    times: tuple[time, ...] = ()
    weekdays: frozenset[int] = frozenset()  # 0 = Monday
    target: int = 0  # target of a quota (per week or per day)
    hint_time: time | None = None

    def is_scheduled_on(self, day: date) -> bool:
        """Return True if timed occurrences exist on this day."""
        if self.kind is RhythmKind.DAILY:
            return True
        if self.kind is RhythmKind.WEEKDAYS:
            return day.weekday() in self.weekdays
        return False


@dataclass(frozen=True, slots=True)
class Ritual:
    """A ritual as the engine sees it."""

    id: str
    name: str
    kind: RitualKind
    rhythm: Rhythm
    profile: str = "simple"
    enabled: bool = True
    track: bool = True  # False: pure reminder, nothing to tick, not counted


@dataclass(slots=True)
class Occurrence:
    """One dated instance of a ritual.

    For a quota, the occurrence is the whole day or week and
    ``count``/``target`` track progress.
    """

    id: str
    ritual_id: str
    day: date
    due: datetime
    state: OccurrenceState = OccurrenceState.PENDING
    done_at: datetime | None = None
    snoozed_until: datetime | None = None
    quota: QuotaPeriod | None = None
    tracked: bool = True
    # Base reminder moments; None means "at the effective due time".
    reminders: tuple[datetime, ...] | None = None
    count: int = 0
    target: int = 1
    days_done: list[date] = field(default_factory=list)
    days_skipped: list[date] = field(default_factory=list)
    detail: dict | None = None

    @property
    def is_open(self) -> bool:
        """Return True if the occurrence still expects an action."""
        return self.state in OPEN_STATES

    def base_reminders(self) -> list[datetime]:
        """Reminder moments before follow-ups, snooze applied."""
        if self.reminders is None:
            return [self.effective_due]
        times = list(self.reminders)
        if self.snoozed_until:
            times = [t for t in times if t > self.snoozed_until] + [self.snoozed_until]
        return sorted(times)

    @property
    def effective_due(self) -> datetime:
        """Due time, taking a snooze into account."""
        if self.snoozed_until and (self.quota or self.state is OccurrenceState.SNOOZED):
            return max(self.due, self.snoozed_until)
        return self.due
