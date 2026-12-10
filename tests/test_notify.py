"""Tests for grouped notifications."""

from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from engine import schedule
from engine.model import Rhythm, RhythmKind, Ritual, RitualKind
from engine.notify import DEFAULT_PROFILES, QuietHours, build_notification, next_wakeup

TZ = ZoneInfo("Europe/Paris")
DAY = date(2026, 3, 2)


def at(h, m=0, day=DAY):
    return datetime.combine(day, time(h, m), tzinfo=TZ)


def ritual(rid, h, m=0):
    return Ritual(rid, rid, RitualKind.INTAKE, Rhythm(RhythmKind.DAILY, times=(time(h, m),)))


RITUALS = [ritual("A", 8), ritual("B", 8), ritual("C", 8, 30)]
PROFILES = {"A": "simple", "B": "insistent", "C": "simple"}


def occs(records, now):
    return schedule.occurrences_for_day(RITUALS, records, DAY, now)


def names(notification):
    return [(i.occurrence.ritual_id, i.followup) for i in notification.items]


def test_spec_example_single_replaced_notification():
    records = {}
    n = build_notification(occs(records, at(8)), PROFILES, DEFAULT_PROFILES, at(8))
    assert names(n) == [("A", False), ("B", False)] and n.sound
    # A is done at 8:10: silent update with B only.
    a = occs(records, at(8, 10))[0]
    records[a.id] = schedule.complete(a, at(8, 10))
    n = build_notification(occs(records, at(8, 10)), PROFILES, DEFAULT_PROFILES,
                           at(8, 10), since=at(8, 5), silent=True)
    assert names(n) == [("B", False)] and not n.sound
    # Next wake-up after the last horizon (8:05): B's follow-up at 8:15.
    assert next_wakeup(occs(records, at(8, 10)), PROFILES, DEFAULT_PROFILES, at(8, 5)) == at(8, 15)
    # 8:30: C is due; B still listed as a follow-up; audible.
    n = build_notification(occs(records, at(8, 30)), PROFILES, DEFAULT_PROFILES,
                           at(8, 30), since=at(8, 20))
    assert names(n) == [("B", True), ("C", False)] and n.sound


def test_grouping_window_pulls_close_items():
    n = build_notification(occs({}, at(8, 27)), PROFILES, DEFAULT_PROFILES, at(8, 27),
                           since=at(8, 20))
    assert [i.occurrence.ritual_id for i in n.items] == ["A", "B", "C"]


def test_none_and_night_profiles():
    profiles = {"A": "none", "B": "night", "C": "simple"}
    n = build_notification(occs({}, at(8)), profiles, DEFAULT_PROFILES, at(8))
    assert names(n) == [("B", False)] and not n.sound


def test_everything_done_clears():
    records = {}
    for o in occs(records, at(9)):
        records[o.id] = schedule.complete(o, at(9))
    n = build_notification(occs(records, at(9)), PROFILES, DEFAULT_PROFILES, at(9))
    assert n.empty


def test_quiet_hours_postpone_to_end():
    quiet = QuietHours(time(22), time(8, 15))
    assert quiet.contains(at(23)) and quiet.contains(at(7)) and not quiet.contains(at(9))
    assert build_notification(occs({}, at(8)), PROFILES, DEFAULT_PROFILES, at(8),
                              quiet=quiet) is None
    wake = next_wakeup(occs({}, at(7)), PROFILES, DEFAULT_PROFILES, at(7), quiet)
    assert wake == at(8, 15)
    n = build_notification(occs({}, wake), PROFILES, DEFAULT_PROFILES, wake,
                           since=at(7), quiet=quiet)
    assert [i.occurrence.ritual_id for i in n.items] == ["A", "B"] and n.sound


def test_snooze_moves_item_out():
    records = {}
    a = occs(records, at(8))[0]
    records[a.id] = schedule.snooze(a, at(8), 30)
    n = build_notification(occs(records, at(8)), PROFILES, DEFAULT_PROFILES, at(8))
    assert [i.occurrence.ritual_id for i in n.items] == ["B"]
    assert next_wakeup(occs(records, at(8)), PROFILES, DEFAULT_PROFILES,
                       at(8, 16)) == at(8, 30)


def test_pure_reminder_shown_once_without_followups():
    reminder = Ritual("R", "R", RitualKind.ACTIVITY,
                      Rhythm(RhythmKind.DAILY, times=(time(8),)), track=False)
    profiles = {"R": "insistent"}
    day_occs = schedule.occurrences_for_day([reminder], {}, DAY, at(8))
    n = build_notification(day_occs, profiles, DEFAULT_PROFILES, at(8))
    assert names(n) == [("R", False)] and n.sound
    assert next_wakeup(day_occs, profiles, DEFAULT_PROFILES, at(8, 5)) is None
    n = build_notification(day_occs, profiles, DEFAULT_PROFILES, at(8, 30), since=at(8, 5))
    assert n.empty


def test_tight_week_escalates_to_insistent():
    friday = date(2026, 3, 6)
    quota = Ritual("Q", "Q", RitualKind.ACTIVITY,
                   Rhythm(RhythmKind.WEEKLY_QUOTA, target=3, hint_time=time(17)),
                   escalate=True)
    records = {schedule.quota_id("Q", friday): {"count": 1}}
    occ = schedule.occurrences_for_day([quota], records, friday, at(17, day=friday))[0]
    assert occ.tight
    profiles = {"Q": "simple"}
    assert next_wakeup([occ], profiles, DEFAULT_PROFILES, at(17, day=friday)) == at(
        17, 15, day=friday)
    later = build_notification([occ], profiles, DEFAULT_PROFILES, at(17, 16, day=friday))
    assert names(later) == [("Q", True)]
    # 2 of 3 on Friday: still some slack, simple profile, no follow-up.
    records = {schedule.quota_id("Q", friday): {"count": 2}}
    calm = schedule.occurrences_for_day([quota], records, friday, at(17, day=friday))[0]
    assert next_wakeup([calm], profiles, DEFAULT_PROFILES, at(17, day=friday)) is None
