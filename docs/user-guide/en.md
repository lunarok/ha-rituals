# Rituals: user guide

> **Status:** version 0.1 (beta). Workout programs, the sidebar panel and the
> dashboard card come in later versions. This guide is updated with every
> release.

## What the integration does

Rituals follows the small things you want to do regularly: **intakes**
(supplements, treatments), **workout sessions** and **activities**
(breathing, stretching, walking…). It reminds you at the right time, in a
single notification, and keeps count of what was done, skipped or missed.

Every ritual produces dated **occurrences**. An occurrence is *pending*,
*done*, *snoozed*, *skipped* or *missed* (once its day, or its week for a
weekly quota, is over).

## Getting started

### Add a person

*Settings → Devices & services → Add integration → Rituals*, then pick a
person (`person.*`). Each person of the household has their own entry, with
their own rituals, notifications and history.

Then open *Configure* on the person's entry to choose the **notification
service** (the person's Companion app) and the reminder settings.

### Add a ritual

On the person's entry, *Add ritual*. Three steps:

1. name, type, rhythm, reminder profile and *Track completion*;
2. schedule: times, days or number of times, depending on the rhythm;
3. details: dose and instructions for an intake, duration and link (guided
   audio, video) for an activity.

Each ritual is a device with its own entities. *Edit ritual* changes it at
any time.

## Types and rhythms

A ritual combines a **type** (what) and a **rhythm** (when).

| Rhythm | Example | Reminders |
|---|---|---|
| Every day | 08:00 and 19:00 | at each time |
| Some days of the week | Monday, Wednesday, Friday at 18:00 | at each time, on those days |
| N times a day | 3 times, no fixed time | at the optional reminder times |
| N times a week | 3 times, flexible days | at the reminder time, on days not done yet |

For *N times a day* and *N times a week*, the occurrence is a counter
(0…N) for the day or the week.

## Reminder profiles and tracking

| Profile | Notification | Follow-ups |
|---|---|---|
| None | no | no |
| Simple | yes | no |
| Insistent | yes | yes (15 and 45 min by default) |
| Night | yes, without sound | no |

**Track completion** decides whether the ritual counts:

- *on*: the ritual is in the list of the day, has a *Done* button, and a
  skipped occurrence counts as **not done** in rates and streaks;
- *off*: a pure reminder. It shows once in the notification and leaves at
  the next update; there is nothing to tick and it is never counted.

A ritual with no reminder and no tracking would do nothing: the form refuses
it.

## Notifications

Rituals keeps **at most one notification** per person on the phone. When
something is due, the notification lists everything due now, including
items due within the **grouping window** (5 min by default) and pending
items being followed up. Each new reminder **replaces** the notification
instead of adding one. Ticking an item anywhere updates it **without
sound**, or removes it when nothing is left.

### Buttons

- Several items: *All done*, *Snooze*, *Open*.
- One item: *Done*, *Snooze*, *Skip*.

The snooze duration is set in the person's options (30 min by default).
*Open* shows the person's list of the day.

### Quiet hours and privacy

Reminders falling in the **quiet hours** are postponed to their end, grouped
in one notification. *Hide details on the lock screen* makes the
notification private on Android: the content shows once the phone is
unlocked.

## Entities

| Entity | Content |
|---|---|
| `todo.rituals_<person>` | today's list: tick an item to mark it done |
| `calendar.rituals_<person>` | past and upcoming occurrences |
| `sensor.rituals_<person>_today` | completion rate of the day, with the lists of pending and done items |
| `sensor.rituals_<person>_week` | completion rate of the week, with weekly quotas |
| per ritual | next due time, streak, *Active* switch to pause it |

## Services

| Service | Effect |
|---|---|
| `rituals.complete` | marks done |
| `rituals.skip` | skips |
| `rituals.snooze` | postpones the reminder (minutes) |

Each service targets an occurrence (`occurrence_id`, the to-do item uid), a
ritual (its device: the current occurrence) or a person (everything due
now).

## Questions

**Is this the Rituals perfume diffuser?** No. That is the *Rituals Perfume
Genie* integration (`rituals_perfume_genie`); both can be installed side by
side.

**What happens to my history?** Occurrences are kept one year by default
(*Keep occurrence history* in the options); workout sessions will always be
kept.
