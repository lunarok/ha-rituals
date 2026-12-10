Rituals beta 5: **fixes and additions after the first real-life test**. Existing rituals keep working without being recreated.

### Fixes
1. **Nothing before a ritual's creation.** A ritual created in the afternoon no longer lists the morning's times as to do, counts them as missed or sends catch-up reminders. A *N times a week* ritual created during the week gets a prorated target that week (`ceil(target × days left / 7)`), and the first day of a *N times a day* ritual never counts as missed. A period paused with the *Active* switch is never missed either. Rituals created with an earlier version start at their earliest recorded completion, or at the update.
2. **Plain landmarks.** *Not tracked* + profile *None* is now allowed: the ritual shows in the calendar and, dimmed, in the panel, without notification, to-do item or count.
3. **Indicative time of quotas** in the panel and the card: `~17:00` for a weekly quota, the next reminder time for a daily one.
7. **`via_device` deprecation.** Ritual devices are now linked to the person by device id: no more warning in the log (removal planned in Home Assistant 2027.8).

### Additions
4. **Programs:** optional `rest_seconds` per block and per exercise (exercise > block > program; in a superset or a circuit, the rest comes after the last exercise of the round), and `"per_side": true` for unilateral exercises: the guided mode asks for left and right, `rituals.log_session` accepts `[left, right]` per set, and the double progression follows the weaker side. Fixed reps (`min` = `max`) raise the load after `sessions_at_top` sessions at the top.
5. **Anchored times:** *Every day* and *Some days of the week* can follow an entity holding a timestamp (a timestamp sensor, `sun.sun` with `next_rising`…), with an offset in minutes and a fallback time. Done records do not move when the anchor does; the next-due sensor shows the anchors.
6. **Escalation of weekly quotas:** option *Insist when the week gets tight*. Once the days left after today are not more than the times left (1 of 3 on Friday), the day's reminder uses the *Insistent* profile, and the panel shows "2 left in 3 days".
8. **Weekly report:** `sensor.rituals_<person>_week` gets `rituals` (done, due, skipped, missed and streak per ritual), `sessions`, `period_start` and `period_end`; new `sensor.rituals_<person>_last_week`, frozen on the previous week, for a Monday report. Landmarks and reminders only are left out.

### Requirements
- Home Assistant **2026.3** or newer. Reload the page (or clear the companion app's cache) after updating.
