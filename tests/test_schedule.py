"""Tests for rhythms, occurrences and statistics."""

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from engine import schedule
from engine.model import OccurrenceState, Rhythm, RhythmKind, Ritual, RitualKind

TZ = ZoneInfo("Europe/Paris")
MONDAY = date(2026, 3, 2)


def at(day: date, h: int, m: int = 0) -> datetime:
    return datetime.combine(day, time(h, m), tzinfo=TZ)


def daily(rid="a", times=((8, 0),)):
    return Ritual(rid, rid.upper(), RitualKind.INTAKE,
                  Rhythm(RhythmKind.DAILY, times=tuple(time(*t) for t in times)))


def weekdays(rid="w", days=(0, 2, 4)):
    return Ritual(rid, rid.upper(), RitualKind.SESSION,
                  Rhythm(RhythmKind.WEEKDAYS, times=(time(18, 0),),
                         weekdays=frozenset(days)))


def quota(rid="q", target=3):
    return Ritual(rid, rid.upper(), RitualKind.ACTIVITY,
                  Rhythm(RhythmKind.WEEKLY_QUOTA, target=target,
                         hint_time=time(17, 0)))


def test_daily_several_times():
    occs = schedule.occurrences_for_day(
        [daily(times=((19, 0), (8, 0), (12, 0)))], {}, MONDAY, at(MONDAY, 7))
    assert [o.due.hour for o in occs] == [8, 12, 19]
    assert all(o.state is OccurrenceState.PENDING for o in occs)


def test_weekdays_only_on_selected_days():
    ritual = weekdays()
    counts = [len(schedule.occurrences_for_day([ritual], {}, MONDAY + timedelta(d),
                                                at(MONDAY, 7))) for d in range(7)]
    assert counts == [1, 0, 1, 0, 1, 0, 0]


def test_disabled_ritual_is_ignored():
    ritual = Ritual("a", "A", RitualKind.INTAKE,
                    Rhythm(RhythmKind.DAILY, times=(time(8),)), enabled=False)
    assert schedule.occurrences_for_day([ritual], {}, MONDAY, at(MONDAY, 7)) == []


def test_open_occurrence_becomes_missed_next_day():
    ritual = daily()
    occ = schedule.occurrences_for_day([ritual], {}, MONDAY, at(MONDAY + timedelta(1), 7))[0]
    assert occ.state is OccurrenceState.MISSED


def test_complete_snooze_skip_records():
    ritual = daily()
    now = at(MONDAY, 8, 5)
    occ = schedule.occurrences_for_day([ritual], {}, MONDAY, now)[0]
    rec = schedule.snooze(occ, now, 30)
    occ = schedule.occurrences_for_day([ritual], {occ.id: rec}, MONDAY, now)[0]
    assert occ.state is OccurrenceState.SNOOZED
    assert occ.effective_due == at(MONDAY, 8, 35)
    rec = schedule.complete(occ, now)
    occ = schedule.occurrences_for_day([ritual], {occ.id: rec}, MONDAY, now)[0]
    assert occ.state is OccurrenceState.DONE
    assert schedule.skip(occ, now)["state"] == OccurrenceState.SKIPPED


def test_weekly_quota_progress_and_daily_spread():
    ritual = quota(target=2)
    records = {}
    now = at(MONDAY, 18)
    occ = schedule.occurrences_for_day([ritual], records, MONDAY, now)[0]
    assert occ.quota and schedule.quota_needs_today(occ, MONDAY)
    records[occ.id] = schedule.complete(occ, now)
    occ = schedule.occurrences_for_day([ritual], records, MONDAY, now)[0]
    assert occ.count == 1 and occ.is_open
    assert not schedule.quota_needs_today(occ, MONDAY)  # already done today
    tuesday = MONDAY + timedelta(1)
    occ = schedule.occurrences_for_day([ritual], records, tuesday, at(tuesday, 9))[0]
    assert schedule.quota_needs_today(occ, tuesday)
    records[occ.id] = schedule.complete(occ, at(tuesday, 9))
    occ = schedule.occurrences_for_day([ritual], records, tuesday, at(tuesday, 9))[0]
    assert occ.state is OccurrenceState.DONE


def test_weekly_quota_missed_after_week():
    ritual = quota(target=3)
    next_monday = MONDAY + timedelta(7)
    occs = list(schedule.occurrences_between([ritual], {}, MONDAY, MONDAY,
                                             at(next_monday, 8)))
    assert occs[0].state is OccurrenceState.MISSED


def test_quota_skip_today_stops_proposal():
    ritual = quota()
    now = at(MONDAY, 18)
    occ = schedule.occurrences_for_day([ritual], {}, MONDAY, now)[0]
    rec = schedule.skip(occ, now)
    occ = schedule.occurrences_for_day([ritual], {occ.id: rec}, MONDAY, now)[0]
    assert not schedule.quota_needs_today(occ, MONDAY)


def test_completion_rate_counts_skipped_as_not_done():
    ritual = daily(times=((8, 0), (12, 0), (19, 0)))
    now = at(MONDAY, 20)
    occs = schedule.occurrences_for_day([ritual], {}, MONDAY, now)
    records = {occs[0].id: schedule.complete(occs[0], now),
               occs[1].id: schedule.skip(occs[1], now)}
    occs = schedule.occurrences_for_day([ritual], records, MONDAY, now)
    assert schedule.completion_rate(occs) == 33.3
    assert schedule.completion_rate([]) is None


def test_streak_days_and_today_in_progress():
    ritual = weekdays(days=(0, 2, 4))
    records = {}
    for d in (0, 2, 4, 7):  # Mon, Wed, Fri, next Mon
        day = MONDAY + timedelta(d)
        occ = schedule.planned_timed(ritual, day, TZ)[0]
        records[occ.id] = schedule.complete(occ, at(day, 18, 30))
    wednesday2 = MONDAY + timedelta(9)
    # Wednesday not yet done: still a streak of 4 (rest days are neutral).
    assert schedule.streak(ritual, records, at(wednesday2, 10)) == 4
    # A missed Friday breaks it.
    del records[schedule.timed_id("w", MONDAY + timedelta(4), time(18))]
    assert schedule.streak(ritual, records, at(wednesday2, 10)) == 1


def test_next_due():
    ritual = daily(times=((8, 0), (19, 0)))
    assert schedule.next_due(ritual, {}, at(MONDAY, 9)) == at(MONDAY, 8)  # overdue
    occ = schedule.planned_timed(ritual, MONDAY, TZ)[0]
    records = {occ.id: schedule.complete(occ, at(MONDAY, 8))}
    assert schedule.next_due(ritual, records, at(MONDAY, 9)) == at(MONDAY, 19)


def daily_quota(rid="h", target=3, times=()):
    return Ritual(rid, rid.upper(), RitualKind.ACTIVITY,
                  Rhythm(RhythmKind.DAILY_QUOTA, target=target,
                         times=tuple(time(*t) for t in times)))


def test_daily_quota_counts_and_misses():
    ritual = daily_quota(target=2)
    now = at(MONDAY, 10)
    occ = schedule.occurrences_for_day([ritual], {}, MONDAY, now)[0]
    assert occ.quota == "day" and occ.target == 2 and occ.base_reminders() == []
    records = {occ.id: schedule.complete(occ, now)}
    occ = schedule.occurrences_for_day([ritual], records, MONDAY, now)[0]
    assert occ.count == 1 and occ.is_open
    assert schedule.completion_rate([occ]) == 50.0
    # Next day, not reached: missed. Streak broken.
    tuesday = MONDAY + timedelta(1)
    occ = schedule.occurrences_for_day([ritual], records, MONDAY, at(tuesday, 8))[0]
    assert occ.state is OccurrenceState.MISSED
    records[occ.id] = schedule.complete(occ, now)
    assert schedule.streak(ritual, records, at(tuesday, 8)) == 1


def test_daily_quota_reminders_at_hint_times():
    ritual = daily_quota(target=3, times=((12, 0), (8, 0)))
    occ = schedule.occurrences_for_day([ritual], {}, MONDAY, at(MONDAY, 9))[0]
    assert [t.hour for t in occ.base_reminders()] == [8, 12]
    assert schedule.next_due(ritual, {}, at(MONDAY, 9)) == at(MONDAY, 12)


def test_untracked_is_never_missed_nor_counted():
    ritual = Ritual("r", "R", RitualKind.ACTIVITY,
                    Rhythm(RhythmKind.DAILY, times=(time(8),)), track=False)
    occs = schedule.occurrences_for_day([ritual], {}, MONDAY, at(MONDAY + timedelta(1), 9))
    assert occs[0].state is OccurrenceState.PENDING and not occs[0].tracked
    assert schedule.completion_rate(occs) is None
    assert schedule.streak(ritual, {}, at(MONDAY, 9)) == 0
