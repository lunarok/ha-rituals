"""Turn rituals and stored records into dated occurrences."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from datetime import date, datetime, time, timedelta, tzinfo
from typing import Any

from .model import (
    CLOSED_OK_STATES,
    Occurrence,
    OccurrenceState,
    RhythmKind,
    Ritual,
)

Record = dict[str, Any]
Records = Mapping[str, Record]

DEFAULT_HINT_TIME = time(9, 0)
STREAK_LOOKBACK_DAYS = 366


def week_start(day: date) -> date:
    """Return the Monday of the ISO week containing ``day``."""
    return day - timedelta(days=day.weekday())


def timed_id(ritual_id: str, day: date, at: time) -> str:
    """Identifier of a timed occurrence."""
    return f"{ritual_id}:{day.isoformat()}T{at.hour:02d}{at.minute:02d}"


def quota_id(ritual_id: str, day: date) -> str:
    """Identifier of the weekly quota occurrence containing ``day``."""
    year, week, _ = day.isocalendar()
    return f"{ritual_id}:{year}-W{week:02d}"


def _at(day: date, at: time, tz: tzinfo) -> datetime:
    return datetime.combine(day, at, tzinfo=tz)


def _parse_dt(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


# ---------------------------------------------------------------------------
# Planning (no state)
# ---------------------------------------------------------------------------


def planned_timed(ritual: Ritual, day: date, tz: tzinfo) -> list[Occurrence]:
    """Timed occurrences of a ritual on one day, before applying records."""
    if not ritual.rhythm.is_scheduled_on(day):
        return []
    return [
        Occurrence(
            id=timed_id(ritual.id, day, at),
            ritual_id=ritual.id,
            day=day,
            due=_at(day, at, tz),
        )
        for at in sorted(ritual.rhythm.times)
    ]


def planned_quota(ritual: Ritual, day: date, tz: tzinfo) -> Occurrence:
    """Weekly quota occurrence of the week containing ``day``."""
    start = week_start(day)
    hint = ritual.rhythm.hint_time or DEFAULT_HINT_TIME
    return Occurrence(
        id=quota_id(ritual.id, day),
        ritual_id=ritual.id,
        day=start,
        due=_at(start, hint, tz),
        quota=True,
        target=max(1, ritual.rhythm.weekly_target),
    )


# ---------------------------------------------------------------------------
# Applying stored records
# ---------------------------------------------------------------------------


def apply_record(occ: Occurrence, record: Record | None, now: datetime) -> Occurrence:
    """Fill an occurrence with its stored record and derive ``missed``."""
    if record:
        occ.state = OccurrenceState(record.get("state", OccurrenceState.PENDING))
        occ.done_at = _parse_dt(record.get("done_at"))
        occ.snoozed_until = _parse_dt(record.get("snoozed_until"))
        occ.detail = record.get("detail")
        if occ.quota:
            occ.count = int(record.get("count", 0))
            occ.days_done = [date.fromisoformat(d) for d in record.get("days_done", [])]
            occ.days_skipped = [
                date.fromisoformat(d) for d in record.get("skipped_days", [])
            ]
    today = now.date()
    if occ.quota:
        if occ.count >= occ.target:
            occ.state = OccurrenceState.DONE
        elif occ.is_open and occ.day + timedelta(days=7) <= today:
            occ.state = OccurrenceState.MISSED
    elif occ.is_open and occ.day < today:
        occ.state = OccurrenceState.MISSED
    return occ


def occurrences_for_day(
    rituals: Iterable[Ritual], records: Records, day: date, now: datetime
) -> list[Occurrence]:
    """All occurrences relevant to ``day`` (timed + weekly quotas), sorted."""
    tz = now.tzinfo
    assert tz is not None
    result: list[Occurrence] = []
    for ritual in rituals:
        if not ritual.enabled:
            continue
        if ritual.rhythm.kind is RhythmKind.WEEKLY_QUOTA:
            occ = planned_quota(ritual, day, tz)
            apply_record(occ, records.get(occ.id), now)
            hint = ritual.rhythm.hint_time or DEFAULT_HINT_TIME
            # Shown on a given day with that day's hint time.
            occ.due = _at(day, hint, tz)
            result.append(occ)
        else:
            for occ in planned_timed(ritual, day, tz):
                result.append(apply_record(occ, records.get(occ.id), now))
    result.sort(key=lambda o: (o.due, o.ritual_id))
    return result


def occurrences_between(
    rituals: Iterable[Ritual],
    records: Records,
    start: date,
    end: date,
    now: datetime,
) -> Iterator[Occurrence]:
    """Timed occurrences from ``start`` to ``end`` inclusive, then quotas.

    Weekly quotas are yielded once per week (``day`` is the Monday).
    """
    tz = now.tzinfo
    assert tz is not None
    rituals = [r for r in rituals if r.enabled]
    day = start
    while day <= end:
        for ritual in rituals:
            if ritual.rhythm.kind is not RhythmKind.WEEKLY_QUOTA:
                for occ in planned_timed(ritual, day, tz):
                    yield apply_record(occ, records.get(occ.id), now)
        day += timedelta(days=1)
    monday = week_start(start)
    while monday <= end:
        for ritual in rituals:
            if ritual.rhythm.kind is RhythmKind.WEEKLY_QUOTA:
                occ = planned_quota(ritual, monday, tz)
                yield apply_record(occ, records.get(occ.id), now)
        monday += timedelta(days=7)


def quota_needs_today(occ: Occurrence, today: date) -> bool:
    """Should a weekly quota be proposed (and reminded) today?

    Yes while the quota is not reached and nothing was logged today, so that
    the flexible days spread over the week.
    """
    return (
        occ.is_open
        and occ.count < occ.target
        and today not in occ.days_done
        and today not in occ.days_skipped
    )


# ---------------------------------------------------------------------------
# Actions: each returns the new record to store
# ---------------------------------------------------------------------------


def complete(occ: Occurrence, now: datetime, *, partial: bool = False,
             detail: dict | None = None) -> Record:
    """Mark as done (or partial). A quota gets one more unit for today."""
    record: Record = {"done_at": now.isoformat()}
    if detail is not None:
        record["detail"] = detail
    if occ.quota:
        days = [d.isoformat() for d in occ.days_done]
        today = now.date().isoformat()
        if today not in days:
            days.append(today)
        count = occ.count + 1
        record.update(count=count, days_done=days)
        record["state"] = (
            OccurrenceState.DONE if count >= occ.target else OccurrenceState.PENDING
        )
        return record
    record["state"] = OccurrenceState.PARTIAL if partial else OccurrenceState.DONE
    return record


def reopen(occ: Occurrence, now: datetime) -> Record | None:
    """Undo the last completion (unchecking a to-do item)."""
    if occ.quota:
        today = now.date()
        days = [d for d in occ.days_done if d != today]
        count = max(0, occ.count - (1 if today in occ.days_done else 0))
        return {
            "state": OccurrenceState.PENDING,
            "count": count,
            "days_done": [d.isoformat() for d in days],
        }
    return None  # no record = pending


def skip(occ: Occurrence, now: datetime) -> Record:
    """Skip deliberately (excluded from completion rates)."""
    if occ.quota:
        # Skipping a quota means "not today": keep the count, remember the day
        # was handled so no more reminders are sent today.
        return {
            "state": OccurrenceState.PENDING,
            "count": occ.count,
            "days_done": [d.isoformat() for d in occ.days_done],
            "skipped_days": [now.date().isoformat()],
        }
    return {"state": OccurrenceState.SKIPPED, "done_at": now.isoformat()}


def snooze(occ: Occurrence, now: datetime, minutes: int) -> Record:
    """Postpone the reminder."""
    record: Record = {
        "state": OccurrenceState.SNOOZED,
        "snoozed_until": (now + timedelta(minutes=minutes)).isoformat(),
    }
    if occ.quota:
        record.update(
            state=OccurrenceState.PENDING,
            count=occ.count,
            days_done=[d.isoformat() for d in occ.days_done],
        )
    return record


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def completion_rate(occs: Iterable[Occurrence], day: date | None = None) -> float | None:
    """Share of done occurrences, skipped ones excluded. None if nothing due.

    Weekly quotas weigh their target; with ``day``, a quota proposed that day
    counts as one item, done if logged that day.
    """
    total = done = 0
    for occ in occs:
        if occ.state is OccurrenceState.SKIPPED:
            continue
        if occ.quota and day is not None:
            total += 1
            done += day in occ.days_done
            continue
        if occ.quota:
            total += occ.target
            done += min(occ.count, occ.target)
            continue
        total += 1
        if occ.state in CLOSED_OK_STATES:
            done += 1
    return round(100 * done / total, 1) if total else None


def streak(ritual: Ritual, records: Records, now: datetime) -> int:
    """Consecutive days (weeks for a quota) fully done, up to now.

    The current day (or week) counts once complete and never breaks the
    streak while still in progress. Days without occurrences are neutral.
    """
    tz = now.tzinfo
    assert tz is not None
    today = now.date()
    count = 0
    if ritual.rhythm.kind is RhythmKind.WEEKLY_QUOTA:
        monday = week_start(today)
        for _ in range(STREAK_LOOKBACK_DAYS // 7):
            occ = apply_record(planned_quota(ritual, monday, tz), records.get(
                quota_id(ritual.id, monday)), now)
            if occ.state is OccurrenceState.DONE:
                count += 1
            elif monday != week_start(today):
                break
            monday -= timedelta(days=7)
        return count
    day = today
    for _ in range(STREAK_LOOKBACK_DAYS):
        occs = [apply_record(o, records.get(o.id), now)
                for o in planned_timed(ritual, day, tz)]
        if occs:
            relevant = [o for o in occs if o.state is not OccurrenceState.SKIPPED]
            if all(o.state in CLOSED_OK_STATES for o in relevant):
                if relevant:
                    count += 1
            elif day != today:
                break
        day -= timedelta(days=1)
    return count


def next_due(ritual: Ritual, records: Records, now: datetime,
             horizon_days: int = 14) -> datetime | None:
    """Next open occurrence due at or after now (or overdue today)."""
    tz = now.tzinfo
    assert tz is not None
    today = now.date()
    if not ritual.enabled:
        return None
    for offset in range(horizon_days):
        day = today + timedelta(days=offset)
        for occ in occurrences_for_day([ritual], records, day, now):
            if occ.quota and not quota_needs_today(occ, day):
                continue
            if occ.is_open and (occ.effective_due >= now or day == today):
                return occ.effective_due
    return None
