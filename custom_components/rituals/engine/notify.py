"""Grouped reminders: one notification at a time per person.

The content of the notification is a pure function of the state: every open
occurrence due now (within the grouping window) whose profile notifies.
Reminder *events* (first reminder, follow-ups) only decide when to recompute
and whether the update plays a sound. Completing an item recomputes the
content silently.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta

from .model import Occurrence

# Times a late item rides along with other rituals' reminders before it
# leaves the notification (it stays open everywhere else).
MAX_CARRIED = 1


@dataclass(frozen=True, slots=True)
class Profile:
    """Reminder profile."""

    key: str
    notify: bool = True
    sound: bool = True
    followups: tuple[int, ...] = ()  # minutes after the due time


DEFAULT_PROFILES: dict[str, Profile] = {
    "none": Profile("none", notify=False, sound=False),
    "simple": Profile("simple"),
    "insistent": Profile("insistent", followups=(15, 45)),
    "night": Profile("night", sound=False),
}


@dataclass(frozen=True, slots=True)
class QuietHours:
    """Quiet hours; may span midnight (e.g. 22:00 → 07:00)."""

    start: time
    end: time

    def contains(self, moment: datetime) -> bool:
        """Return True if ``moment`` falls in quiet hours."""
        t = moment.timetz().replace(tzinfo=None)
        if self.start == self.end:
            return False
        if self.start < self.end:
            return self.start <= t < self.end
        return t >= self.start or t < self.end

    def release(self, moment: datetime) -> datetime:
        """Return ``moment``, or the end of the quiet period containing it."""
        if not self.contains(moment):
            return moment
        end = datetime.combine(moment.date(), self.end, tzinfo=moment.tzinfo)
        if end <= moment:
            end += timedelta(days=1)
        return end


@dataclass(slots=True)
class NotificationItem:
    """One line of the grouped notification."""

    occurrence: Occurrence
    followup: bool
    # Has a reminder event of its own in this update (due now, or follow-up).
    current: bool = True

    @property
    def rank(self) -> int:
        """Line order: due now, then follow-ups and late items, then quotas."""
        if self.occurrence.quota:
            return 2
        return 0 if self.current and not self.followup else 1


@dataclass(slots=True)
class Notification:
    """What the phone should show now."""

    items: list[NotificationItem] = field(default_factory=list)
    sound: bool = False
    # The reminder moment this update is for (latest event in the window).
    moment: datetime | None = None

    @property
    def empty(self) -> bool:
        """Return True when the notification should be cleared."""
        return not self.items

    def due_now(self) -> list[Occurrence]:
        """What "Done" validates: items due at this moment (and follow-ups).

        A quota listed along with them is left alone: it is validated only
        when it is the only thing due. Late items (reminded earlier, nothing
        new now) are not validated either.
        """
        timed = [i.occurrence for i in self.items
                 if not i.occurrence.quota and (i.current or i.followup)]
        if timed:
            return timed
        return [i.occurrence for i in self.items if i.current]


def _profile(occ: Occurrence, ritual_profiles: Mapping[str, str],
             profiles: Mapping[str, Profile]) -> Profile:
    # A weekly quota running out of days escalates to the insistent profile.
    key = "insistent" if occ.tight else ritual_profiles.get(occ.ritual_id, "simple")
    return profiles.get(key) or DEFAULT_PROFILES["simple"]


def reminder_times(occ: Occurrence, profile: Profile,
                   quiet: QuietHours | None = None) -> list[datetime]:
    """Moments a reminder event fires for this occurrence."""
    if not profile.notify or not occ.is_open:
        return []
    times = []
    for base in occ.base_reminders():
        times.append(base)
        if occ.tracked:  # a pure reminder is never followed up
            times += [base + timedelta(minutes=m) for m in profile.followups]
    if quiet:
        times = [quiet.release(t) for t in times]
    return sorted(set(times))


def next_wakeup(
    occs: Iterable[Occurrence],
    ritual_profiles: Mapping[str, str],
    profiles: Mapping[str, Profile],
    after: datetime,
    quiet: QuietHours | None = None,
) -> datetime | None:
    """Earliest reminder event strictly after ``after``."""
    best: datetime | None = None
    for occ in occs:
        for moment in reminder_times(occ, _profile(occ, ritual_profiles, profiles), quiet):
            if moment > after and (best is None or moment < best):
                best = moment
    return best


def build_notification(
    occs: Iterable[Occurrence],
    ritual_profiles: Mapping[str, str],
    profiles: Mapping[str, Profile],
    now: datetime,
    *,
    window: timedelta = timedelta(minutes=5),
    since: datetime | None = None,
    quiet: QuietHours | None = None,
    silent: bool = False,
    shown: Iterable[str] = (),
    current: Iterable[str] = (),
    carried: Mapping[str, int] | None = None,
    max_carried: int = MAX_CARRIED,
) -> Notification | None:
    """Compute the notification to display at ``now``.

    ``since`` is the horizon of the previous dispatch (its ``now + window``):
    a reminder event in ``(since, now + window]`` makes the update audible,
    so an event pulled forward by the window never rings twice. ``silent``
    forces a quiet update (an item was ticked off).

    A quota (weekly, or daily outside its reminder times) is listed only at
    its own reminder events; afterwards it is not brought back by other
    rituals' reminders. A silent update keeps it if it is ``shown``, and
    keeps the ``current`` items of the last audible update (and its moment).
    An item with no reminder of its own any more (late, or past its last
    follow-up) rides along with other rituals' reminders at most
    ``max_carried`` times (``carried`` counts them), then leaves the
    notification: it stays open in the panel and the to-do list.
    Returns None during quiet hours (leave the phone alone).
    """
    carried = carried or {}
    if quiet and quiet.contains(now):
        return None
    horizon = now + window
    shown = set(shown)
    current_ids = set(current)
    notification = Notification()
    for occ in occs:
        profile = _profile(occ, ritual_profiles, profiles)
        bases = [b for b in occ.base_reminders() if b <= horizon]
        if not profile.notify or not occ.is_open or not bases:
            continue
        events = [t for t in reminder_times(occ, profile, quiet)
                  if (since is None or t > since) and t <= horizon]
        is_current = occ.id in current_ids if silent else bool(events)
        if occ.quota and not is_current and not (silent and occ.id in shown):
            continue  # a quota rides only on its own reminders
        if (not silent and not events and not occ.quota
                and carried.get(occ.id, 0) >= max_carried):
            continue  # reminded enough: no longer carried along
        if not occ.tracked and not any(since is None or b > since for b in bases):
            # A pure reminder is shown once, then dropped on the next update.
            continue
        # Labelled as a follow-up once one of its follow-up moments has come.
        followup = occ.tracked and any(
            b + timedelta(minutes=m) <= now for b in bases for m in profile.followups
        )
        notification.items.append(NotificationItem(occ, followup=followup,
                                                    current=is_current))
        if events and not silent:
            latest = max(events)
            if notification.moment is None or latest > notification.moment:
                notification.moment = latest
        if not silent and profile.sound and events:
            notification.sound = True
    notification.items.sort(
        key=lambda i: (i.rank, i.occurrence.effective_due, i.occurrence.id))
    return notification
