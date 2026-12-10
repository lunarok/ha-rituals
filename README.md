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

Early development (0.1.0 beta). Available now:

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
- services `rituals.complete`, `rituals.skip`, `rituals.snooze`;
- **one grouped notification** per person (see below).

Coming next: workout programs with double progression, the sidebar panel and
a dashboard card.

## Notifications

Pick the person's Companion app service in the entry's options. Rituals then
keeps **at most one notification** on the phone:

- when something is due, one notification lists everything due now
  (including items due within the grouping window, 5 min by default) and
  pending items whose profile plans a follow-up;
- it always uses the same tag, so each update **replaces** the previous one;
- ticking an item anywhere (notification, to-do list, service) updates it
  **silently**, or clears it when nothing is left;
- buttons: *All done*, *Snooze*, *Open* for several items; *Done*, *Snooze*,
  *Skip* for one;
- reminder profiles: *none* (counted, never notified), *simple*, *insistent*
  (follow-ups, 15 and 45 min by default), *night* (listed without sound);
- quiet hours postpone reminders to their end; *Hide details on the lock
  screen* makes the notification private on Android.

Pure reminders (completion not tracked) appear once and leave at the next
update.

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

## Icon

A looped arrow around a check mark: a habit, done again and again. The
arrow's colour follows the day, from morning orange through sage and
eucalyptus to evening indigo, with a lighter variant for dark mode.

The PNG files are in `custom_components/rituals/brand/` (`icon.png` 256×256,
`icon@2x.png` 512×512, and the `dark_` variants). Home Assistant 2026.3 and
later reads this folder directly, so no PR to `home-assistant/brands` is
needed. The SVG sources and the script that writes them are in
`assets/brand/`.

## Releases

1. In a pull request, bump `version` in
   `custom_components/rituals/manifest.json` and, optionally, write the notes
   in `docs/releases/vX.Y.Z.md` (otherwise GitHub generates them from the
   merged pull requests).
2. Once merged: *Actions → Release → Run workflow* on `main`. The workflow
   checks the version is new, runs the validation, tags `vX.Y.Z` and
   publishes the release with `rituals.zip`, which HACS installs. A version
   with a suffix (`0.1.0-beta.1`) is published as a pre-release.

## Development

```bash
pip install -r requirements_test.txt
pytest
```

The scheduling engine (`custom_components/rituals/engine/`) does not import
Home Assistant and can be tested with plain `pytest`.

## License

GPL-3.0, see [LICENSE](LICENSE).
