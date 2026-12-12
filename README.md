# Rituals for Home Assistant

Habit and wellbeing routine tracker for Home Assistant: intakes (supplements,
treatments), workout sessions with assisted progression, recurring activities
(breathing, stretching, walking…). Grouped reminders, done / not done tracking,
follow-ups.

> **Not the Rituals perfume diffuser.** This integration (`rituals`) is
> unrelated to the official *Rituals Perfume Genie* integration
> (`rituals_perfume_genie`). Both can be installed side by side.

**User guide:** [English](docs/user-guide/en.md) ·
[Français](docs/user-guide/fr.md) · [Deutsch](docs/user-guide/de.md) ·
[Español](docs/user-guide/es.md) · [Bahasa Indonesia](docs/user-guide/id.md)

The interface, the notification texts, the user guide and the release notes
are available in English, French, German, Spanish and Indonesian.

## Screenshots

Sample data, from the test environment.

| Today | Week |
| --- | --- |
| ![Today: the rituals of the day, with Done / Skip / Snooze](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/panel-today.png) | ![Week: one row per ritual, one column per day](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/panel-week.png) |

| Statistics |
| --- |
| ![Statistics: regularity per week and per ritual, load curves](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/panel-stats.png) |

| Instructions (Markdown) | Guided session | Program editor | Dashboard card |
| --- | --- | --- | --- |
| ![A ritual with Markdown instructions and its timer](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/dialog-markdown.png) | ![Guided session: one set per screen, superset round by round](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/session-guided.png) | ![Visual program editor](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/program-editor.png) | ![Dashboard card](https://raw.githubusercontent.com/lunarok/ha-rituals/main/docs/images/card.png) |

## Status

Version 1.1. Available now:

- one config entry per **person** (`person.*`), with options for reminders
  (notification service, quiet hours, grouping window, follow-up delays,
  lock-screen privacy) and history retention;
- one **ritual** per subentry: *type* (intake, workout session, activity) ×
  *rhythm* (every day at set times, some weekdays at set times, N times a day
  without fixed time, N times a week with flexible days) × reminder profile,
  and whether completion is *tracked* (off = pure reminder, nothing to tick;
  off with the profile *None* = a plain landmark in the calendar). Times can
  also follow an **anchor entity** holding a timestamp (± minutes); a weekly
  quota can **escalate** to the insistent profile when the week gets tight;
- a ritual exists from its creation: nothing earlier is listed or missed,
  the first week of a weekly quota is prorated, and a paused period is never
  missed;
- entities per person: `todo.rituals_<person>` (today's list, tick = done),
  `calendar.rituals_<person>`, `sensor.rituals_<person>_today` and
  `sensor.rituals_<person>_week` and `sensor.rituals_<person>_last_week`
  (completion rates, with a per-ritual and per-session report for automations);
- entities per ritual (one device each): next due time, streak, active/paused
  switch;
- services `rituals.complete`, `rituals.skip`, `rituals.snooze`,
  `rituals.import_program`, `rituals.log_session`,
  `rituals.accept_progression`, `rituals.set_load`, `rituals.restock`,
  `rituals.export`;
- **Assist and AI agents**: intents to tick, skip, snooze, restock and ask
  what is left by the ritual's name, offered as tools to LLM conversation
  agents once the person's to-do list is exposed; example sentences for the
  built-in agent in `docs/custom_sentences/`; a per-ritual option keeps a
  ritual out of reach;
- **one grouped notification** per person (see below);
- **stock of intakes** (optional): each take uses the stock, the days left
  follow the rhythm, and a low stock shows in the panel and the notification
  and fires `rituals_stock_low` once;
- **workout sessions**: JSON programs, session logging, double progression
  proposals, one sensor per exercise, export (see the user guide). Optional
  exercise fields: `rest_seconds` (also on a block; exercise > block >
  program, after the last exercise of a superset/circuit round) and
  `per_side` (reps logged as `[left, right]`, progression on the weaker
  side); fixed reps (`min` = `max`) are allowed; a level can be a **harder
  variant** with its own reps, instructions and media (knee push-ups, then
  push-ups); optional `notes` on the program and `note` on a block, shown in
  the guided session;
- a **sidebar panel** for every user (Today, Tomorrow, Week, Sessions in
  guided mode, one set per screen, supersets and circuits round by round,
  with an intro screen and program notes, Statistics by week or
  by day, History) and a **dashboard card** `custom:rituals-card` (rituals of the
  day), both shipped with the integration: no resource to add. A page left
  open across an update offers to reload;
- instructions in **Markdown** (bold, lists, links, headings, quotes),
  shown formatted in the panel and the card, as plain text in the calendar;
- a **visual program editor** (blocks, exercises, loads, levels,
  progression), with the JSON kept as a second tab and every change checked
  before saving;
- **diagnostics** (personal text redacted) and **repair issues** (missing
  notification service, outdated dashboard resource).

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
   `custom_components/rituals/manifest.json` and write the notes in
   `docs/releases/vX.Y.Z/<lang>.md` for every language (`en`, `fr`, `de`,
   `es`, `id`), updating the user guides in `docs/user-guide/` as needed.
2. Once merged, the **Release** workflow starts by itself (a change to
   `manifest.json` on `main`; it can also be run by hand from *Actions →
   Release → Run workflow*). A manifest change that keeps a released version
   publishes nothing. The workflow checks the version is new and its notes exist in every language, runs the
   validation, tags `vX.Y.Z` and publishes the release with `rituals.zip`,
   which HACS installs. The notes show English first, the other languages
   folded, then the merged pull requests. A version with a suffix
   (`0.1.0-beta.1`) is published as a pre-release.

## Languages

Every pull request is checked (`tests/test_translations.py`,
`tests/test_docs.py`): the same labels, non-empty, with the same placeholders
in every language; the notification texts; user guides with the same
headings, tables and figures as English; release notes for every version in
every language, including the version in `manifest.json`.

## Development

```bash
pip install -r requirements_test.txt
pytest
```

The scheduling engine (`custom_components/rituals/engine/`) does not import
Home Assistant and can be tested with plain `pytest`.

## License

GPL-3.0, see [LICENSE](LICENSE).
