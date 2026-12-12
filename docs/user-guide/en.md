# Rituals: user guide

> **Status:** version 1.1 (stable). This guide is updated with every release.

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

1. name, type, rhythm, reminder profile, *Track completion* and *Voice assistants and AI agents*;
2. schedule: times, days or number of times, depending on the rhythm;
3. details: dose and instructions for an intake, duration and link (guided
   audio, video) for an activity.

Each ritual is a device with its own entities. *Edit ritual* changes it at
any time.

### Instructions in Markdown

The instructions of a ritual, and those of an exercise in a program, accept
**Markdown**: they show formatted in the panel, the card and the guided
session, and as plain text in the calendar (Assist reads it too).

- paragraphs and single line breaks;
- `**bold**` and `*italic*`;
- lists `- item` and `1. item`;
- links `[text](https://…)`;
- headings `### Title`;
- quotes `> Careful…` for a warning.

Pictures and raw HTML are not supported.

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

A ritual starts when it is created: occurrences before that moment do
not exist, so nothing from earlier in the day is listed or missed. A
*N times a week* ritual created during the week gets a prorated target that
week (3 a week created on Thursday: 2). Pausing a ritual with its *Active*
switch works the same way: the paused period is never missed.

Instead of (or as well as) fixed times, *Every day* and *Some days of the
week* can follow an **anchor entity** holding a timestamp (a timestamp
sensor, or `sun.sun` with the `next_rising` attribute), with an offset in
minutes. The time follows the entity's time of day; a fallback time is used
when the entity has none.

*N times a week* can **insist when the week gets tight**: once the days left
after today are not more than the times left (1 of 3 on Friday), the day's
reminder uses the *Insistent* profile, and the panel shows how many are left.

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

With tracking *off* and the profile *None*, the ritual is a plain
**landmark**: it shows in the calendar and, dimmed, in the panel, but it is
never notified, never in the to-do list and never counted.

## Stock of intakes

An intake can follow its **stock**: in the ritual's details, set *Stock used
per take* (1 capsule, 2 drops, 0.5 for half a tablet…), optionally its unit
and *Stock alert* (7 days by default). Leave *Stock used per take* empty not
to follow the stock.

- Enter the stock once in the panel (the ritual's dialog, *Stock*: *Add* a
  new box or *Set to* after counting) or with `rituals.restock`.
- Each take marked done uses *Stock used per take*; undoing it gives it
  back. Until the stock is entered, nothing is counted.
- The days left follow the rhythm (two takes a day use twice as fast). When
  they reach the alert, the ritual's line in the panel and in the
  notification says so, and the event `rituals_stock_low` is fired once, for
  your own automations (shopping list, message…).
- The sensor *Stock* of the ritual gives the quantity, with `days_left` and
  `low` as attributes.

## Notifications

Rituals keeps **at most one notification** per person on the phone. When
something is due, the notification lists everything due now, including
items due within the **grouping window** (5 min by default) and pending
items being followed up. Each new reminder **replaces** the notification
instead of adding one. Ticking an item anywhere updates it **without
sound**, or removes it when nothing is left.

An item left unanswered after its own reminders (and follow-ups) is
listed once more with the next ritual's reminder, with its time (*since
08:00*), then leaves the notification: reminders no longer pile up all
day. It stays open in the panel and the to-do list until the end of the
day, when it counts as missed.

### Buttons

The title shows the time of the reminder that triggered it. Lines read in
this order: what is due now, then follow-ups *(reminder)*, then quotas
*(1/3 this week)*. An item still pending from earlier keeps its own time
*(since 12:00)*. A *N per week* or *N per day* ritual only appears at its
own reminders, never riding along with another ritual's. Landmarks never
appear.

- One item: *Done*, *Snooze*, *Skip*.
- Several items, all due now: *All done*, *Snooze*, *Open*.
- Two items, not both due now (a late item or a quota): one *✓ name*
  button per item, and *Open*.
- More items: *✓ name* (or *✓ N*) ticks only what is due now, *Snooze*,
  *Open*. Earlier items and quotas are ticked from the panel.

Android shows at most three buttons. After *All done* or *Snooze*, the
notification updates silently and does not come back with the other
items. The snooze duration is set in the person's options (30 min by
default). *Open* leads to the **Rituals panel**, straight on the ritual
when the notification shows only one (a session opens on its guided mode).

### Quiet hours and privacy

Reminders falling in the **quiet hours** are postponed to their end, grouped
in one notification. *Hide details on the lock screen* makes the
notification private on Android: the content shows once the phone is
unlocked.

## Workout sessions

### Program

A *workout session* ritual follows a **program**: a JSON document with blocks
(single, superset, circuit) of exercises. Each exercise has a number of sets,
a rep range and a load. Import it with `rituals.import_program` (target: the
ritual's device); importing again replaces it and keeps the history of
exercises that are still there.

```json
{"name": "Full body A", "rest_seconds": 90, "blocks": [
  {"id": "A", "type": "superset", "exercises": [
    {"id": "squat", "name": "Squat", "sets": 4, "reps": {"min": 8, "max": 15},
     "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}}]}]}
```

| Load type | Settings | Progression |
|---|---|---|
| `weight` | unit (kg or lb), step, start | + step |
| `level` | ordered list of levels, start | next level |
| `bodyweight` | none | reps only |
| `time` | step in seconds, start | + step (reps are seconds) |

Optional: `rest_seconds` on a block or an exercise (the exercise's wins,
then the block's, then the program's; in a superset or a circuit, the rest
comes after the last exercise of the round), and `"per_side": true` for a
unilateral exercise: the guided mode asks for left and right, and the
progression follows the weaker side. Fixed reps (`"reps": {"min": 12,
"max": 12}`) are allowed.

### Harder variants

A `level` load can move to a **harder variant** of the exercise (knee
push-ups, then push-ups). A level is then an object with its own `reps`,
`instructions` and `media`; each one is optional and replaces the
exercise's own while that level is the current load. Plain names and
variants can be mixed, so existing programs keep working.

```json
{"id": "pushups", "name": "Push-ups", "sets": 3, "reps": {"min": 8, "max": 15},
 "load": {"type": "level", "levels": [
   "Knee push-ups",
   {"name": "Push-ups", "reps": {"min": 5, "max": 10},
    "instructions": "Body straight, chest to the floor."}]}}
```

The progression follows the rep range of the current level, and the
proposal says to start the next level again from its own min (here 5). The
guided mode shows the reps, instructions and media of the current level. In
the editor, the button next to a level opens its details; leave a field
empty to keep the exercise's own.

### Notes

Two optional Markdown texts: `notes` on the program (general rules, shown
on the intro screen of the guided session and in the Sessions tab) and
`note` on a block (shown above the block's first exercise). The editor has
a field for each.

```json
{"name": "Full body A", "notes": "Breathe out on the effort.",
 "blocks": [{"id": "A", "type": "superset",
   "note": "Alternate A1 and A2, rest after A2.", "exercises": []}]}
```

### Editing the program

In the panel, **Sessions** tab, *Program* opens the editor (*Create the
program* for a session without one). It has two tabs:

- **Editor**: the program name and default rest, then one card per block
  (id, type *single* / *superset* / *circuit*, optional rest after the last
  exercise of the round) with its exercises. Collapsed, an exercise reads
  like `A1 · Squat · 3 × 12–15 · 10 kg`; open it to change its sets, reps
  (*Fixed* aligns max on min), *per side*, load (weight: unit, step, start;
  levels: editable list and starting level; time: step in seconds;
  bodyweight), progression, rest, instructions (*Write* / *Preview*) and
  media. Arrows move blocks and exercises; exercises can be duplicated.
- **JSON**: the program as text, to paste, download or load a file. The
  editor reloads from valid JSON only.

Every change is checked by Home Assistant: an error shows under its field and
*Save* stays disabled until it is fixed. Before saving, the editor lists what
the change does to the history:

- an exercise with a history removed: the history is kept but no longer
  shown;
- a new identifier for the same exercise: the history does not follow;
- a changed start load while the exercise already has a current load: the
  current load is kept, unless you tick *Set the load to …*;
- the current level removed from the list.

The **identifier** of an exercise is made from its name when it is created.
Once the exercise has a history it is locked: history and load are attached
to it.

### Logging a session

`rituals.log_session` records the reps of each set (and the load, if it
changed) and marks the session done; it is *partial* when sets are missing.
Each exercise gets a sensor: current load, since when, last session and
whether a progression is proposed.

### Supersets and circuits

The guided session follows a **plan** computed by Home Assistant: one
screen per set, with a single counter (two for `per_side`).

- A **superset** or **circuit** is done **round by round**: A1 set 1, A2
  set 1, rest, A1 set 2, A2 set 2, rest… A block has as many rounds as its
  exercise with the most sets; one with fewer sets drops out of the last
  rounds. A **single** block is done exercise by exercise, all sets in a
  row.
- **Rest** comes after the last exercise of each round (the block's rest,
  else the program's), also before the next block; inside a round the
  exercises are chained (*Chain: A2 …*) unless an exercise sets its own
  rest. A rest screen starts by itself, says what comes next and offers
  *Skip the rest* and *+15 s*; the phone vibrates or beeps at the end when
  the browser allows it.
- The counter is **pre-filled** with the same set of the last session, else
  the previous set of this session, else the bottom of the range. A
  `time` exercise has an effort timer.
- *Previous* keeps the values entered. *Skip this set* leaves one set out;
  *Skip this exercise* removes its remaining sets.
- A **recap** shows every set before *Save the session*: correct any value
  there. The history is the same as exercise by exercise.
- The intro screen offers the order (*By rounds* or *Exercise by
  exercise*), remembered on this device. The screen stays on during the
  session; closing it asks before losing the sets, and a session left
  unsaved can be resumed within the hour.

### Double progression

Each exercise has a rep range [min, max]. When **every set** reaches max for
`sessions_at_top` sessions in a row (2 by default), Rituals **proposes** the
next step (load + step or next level) and to start again from min. It is
never applied on its own: answer with `rituals.accept_progression`. A
refused proposal comes back after the same number of sessions.
`rituals.set_load` sets a load by hand. History is never purged.

## Panel and card

### Sidebar panel

The **Rituals** entry in the sidebar is open to every user: each one sees
their own person (the person linked to their Home Assistant user), and
administrators can switch between all people. It has six tabs:

- **Today**: the day's list with *Done*, *Skip*, *Snooze* and *Undo*. Tap
  a ritual for its details: dose, instructions, link and a timer for
  activities with a duration.
- **Tomorrow**: the next day's list, read only, to see what is coming
  (a session shows its intro screen).
- **Week**: a grid ritual × day with the state of each occurrence and the
  progress of weekly quotas; browse past weeks.
- **Sessions**: the guided mode, one set at a time (*Done* on a
  session's line opens it too). Adjust the reps of
  each set with − / +, start the rest timer, skip an exercise, accept or
  refuse a proposed progression and see the trend of the load. *Finish the
  session* logs it. *Program* opens the program editor.
  A session opens on an **intro screen**: program name, notes, the
  ritual's instructions, a summary (blocks · exercises · ~minutes) and
  *Start*; ⓘ shows the notes again during the session, and a block's note
  appears above its first exercise. Each session card shows the program
  notes (folded when long) and a table of current loads with the sessions
  at the top of the range (↑: a progression is waiting).
- **Statistics**: regularity week by week (overall, then one row per ritual) and
  the load curve of each exercise, over 4 to 52 weeks.
  Every tracked ritual is listed, even with nothing due yet; periods
  before a ritual was created are hatched (*not created yet*) and do not
  count. *Last 30 days* shows one bar per day, the rate of the day sensor
  at the end of each day.
- **History**: the last days (7 to 365) and the JSON export.

Everything updates live when a ritual is ticked elsewhere (notification,
to-do list, automation).

### Dashboard card

The card shows the rituals of the day with their buttons, and a shortcut to
the panel. It needs no resource to add: search *Rituals* in the card picker,
or use YAML:

```yaml
type: custom:rituals-card
title: Rituals          # optional
entry_id: 0123abcd...   # optional: the viewer's own person by default
hide_closed: false      # optional
```

## Entities

| Entity | Content |
|---|---|
| `todo.rituals_<person>` | today's list: tick an item to mark it done |
| `calendar.rituals_<person>` | past and upcoming occurrences |
| `sensor.rituals_<person>_today` | completion rate of the day, with the lists of pending and done items |
| `sensor.rituals_<person>_week` | completion rate of the week, with weekly quotas and a report per ritual and per session |
| `sensor.rituals_<person>_last_week` | the same for the previous week, frozen: handy for a Monday report |
| per ritual | next due time, streak, *Active* switch to pause it |
| per intake with a stock | stock left, days left, low |
| per exercise | current load, since when, progression proposed |

## Services

| Service | Effect |
|---|---|
| `rituals.complete` | marks done |
| `rituals.skip` | skips |
| `rituals.snooze` | postpones the reminder (minutes) |
| `rituals.import_program` | imports a workout program |
| `rituals.log_session` | records a session |
| `rituals.accept_progression` | accepts or refuses a proposed step |
| `rituals.set_load` | sets a load by hand |
| `rituals.restock` | adds to or sets the stock of an intake |
| `rituals.export` | exports history (JSON or CSV) |

Each service targets an occurrence (`occurrence_id`, the to-do item uid), a
ritual (its device: the current occurrence) or a person (everything due
now).

## Assist and AI agents

Rituals adds five intents to Home Assistant:

| Intent | Effect |
|---|---|
| `RitualsComplete` | marks a ritual done, by its name |
| `RitualsSkip` | skips it |
| `RitualsSnooze` | postpones its reminder (minutes) |
| `RitualsRestock` | adds a quantity to the stock of an intake |
| `RitualsStatus` | what is left today or planned tomorrow, the progress of the day and the rate of the week; with a name, the state, streak, next time and stock of that ritual |

**AI agents** (OpenAI, Anthropic, Ollama… conversation agents with the
*Assist* API, and the MCP server) get them as tools as soon as a person's
Rituals to-do list is exposed in *Settings → Voice assistants → Expose*.
Nothing else to set up: "I took my vitamin D", "what's left for today?".

**The built-in Assist agent** only understands its own sentences: copy the
example file of your language, `custom_sentences/<lang>/rituals.yaml` in the
`docs` folder of the repository, to `<config>/custom_sentences/<lang>/` and
restart Home Assistant. Adapt the sentences as you like.

Who and what can be reached:

- a person's rituals only if that person's to-do list is exposed to the
  assistant;
- without a person in the request, the person linked to the speaking user
  comes first;
- a ritual only if its *Voice assistants and AI agents* option is on (on by
  default). Turn it off for a ritual you prefer to keep out of a cloud
  agent, such as a medication. The option only covers the Rituals intents:
  the to-do list and the calendar follow their own exposure;
- a reminder-only ritual (not tracked) can be snoozed but not ticked; a
  landmark is never reached.

The name is matched without case or accents, and a part of it is enough
when only one ritual matches.

## Questions

**Is this the Rituals perfume diffuser?** No. That is the *Rituals Perfume
Genie* integration (`rituals_perfume_genie`); both can be installed side by
side.

**What happens to my history?** Occurrences are kept one year by default
(*Keep occurrence history* in the options); workout sessions will always be
kept.

**Can Assist answer questions about my day?** Yes: expose
`calendar.rituals_<person>` to Assist. Each event carries the ritual's dose,
instructions, link (and a summary for a session with a program), then its
state ("To do", "Done at 08:12"…); landmarks carry their instructions only.
A *N times a week* ritual shows as one event per day at its reminder time:
the days it was done, then today and the days left while the target is not
reached.

**The panel or the card stays blank after an update.** Every release
serves its files under a new address, and a page left open across an update
shows *Rituals has been updated* with a *Reload* button. A dashboard
resource added by hand under `/rituals_static/` no longer works (the address
was removed in 0.12.0): a repair in *Settings → System → Repairs* says so;
remove the resource, the card is loaded automatically.

**No reminder reaches the phone.** If the notification service chosen for a
person no longer exists (companion app removed, phone renamed), a repair
says so: choose the current `notify.mobile_app_…` service in the person's
options.

**What to attach to a bug report?** The diagnostics of the person
(*Settings → Devices & services → Rituals → ⋮ → Download diagnostics*).
Names, doses, instructions and links are redacted.
