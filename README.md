# Rituals for Home Assistant

Habit and wellbeing routine tracker for Home Assistant: intakes (supplements,
treatments), workout sessions with assisted progression, recurring activities
(breathing, stretching, walking…). Grouped reminders, done / not done tracking,
follow-ups.

> **Not the Rituals perfume diffuser.** This integration (`rituals`) is
> unrelated to the official *Rituals Perfume Genie* integration
> (`rituals_perfume_genie`). Both can be installed side by side.

🇫🇷 Suivi des rituels et habitudes de bien-être : prises, séances de
renforcement, activités récurrentes, avec rappels groupés et relances.
L'interface est disponible en français.

## Status

Early development (0.1.0). Available now:

- one config entry per **person** (`person.*`), with options for reminders
  (notification service, quiet hours, grouping window, follow-up delays,
  lock-screen privacy) and history retention;
- one **ritual** per subentry: *type* (intake, workout session, activity) ×
  *rhythm* (every day at set times, some weekdays at set times, N times a day
  without fixed time, N times a week with flexible days) × reminder profile,
  and whether completion is *tracked* (off = pure reminder, nothing to tick);
- entities per person: `todo.rituals_<person>` (today's list, tick = done),
  `calendar.rituals_<person>`, `sensor.rituals_<person>_today` and
  `sensor.rituals_<person>_week` (completion rates);
- entities per ritual (one device each): next due time, streak, active/paused
  switch;
- services `rituals.complete`, `rituals.skip`, `rituals.snooze`.

Coming next: the single grouped notification (one notification at a time per
person, replaced in place, actionable), workout programs with double
progression, the sidebar panel and a dashboard card.

## Installation (HACS)

1. HACS → ⋮ → *Custom repositories* → add `https://github.com/lunarok/ha-rituals`
   as an *Integration*.
2. Install **Rituals**, restart Home Assistant.
3. *Settings → Devices & services → Add integration → Rituals*, pick a person.
4. On the person's entry, *Add ritual*.

## Concepts

Every ritual produces dated **occurrences** with a state: `pending`, `done`,
`partial`, `snoozed`, `skipped`, `missed` (once the day, or the week for a
quota, is over). For a tracked ritual, a skipped occurrence counts as not done;
untracked rituals (pure reminders) are never counted. For "N times a day" and
"N times a week", the occurrence is the day's or week's quota (0…N); a weekly
quota is proposed each day until reached, except on days already done.

## Development

```bash
pip install pytest-homeassistant-custom-component
pytest
```

The scheduling engine (`custom_components/rituals/engine/`) does not import
Home Assistant and can be tested with plain `pytest`.

## License

GPL-3.0, see [LICENSE](LICENSE).
