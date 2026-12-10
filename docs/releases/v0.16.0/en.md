Rituals **0.16.0**: **program notes, a Tomorrow tab and fuller statistics**. Nothing to do on your side: existing programs keep working.

### New
1. **Program and block notes.** A program can carry `notes` and a block a `note` (Markdown, optional). The guided session now opens on an intro screen: program name, notes, the ritual's instructions, a summary (blocks · exercises · ~minutes) and *Start*. The ⓘ button shows the notes again during the session, and a block's note appears above its first exercise. The visual editor has a field for each, with preview.
2. **Tomorrow tab.** Between Today and Week, the next day's list, read only.
3. **Sessions tab.** Each session shows its program notes (folded when long) and a table of current loads with the sessions at the top of the range, plus a link to the curves.
4. **Statistics.** Every tracked ritual is listed, even with nothing due yet. Periods before a ritual was created are hatched and no longer count. New *Last 30 days* view: one bar per day, the rate of the day sensor at the end of each day.

### Changes
- Editor: *Fixed* is ticked when an exercise's min and max reps are equal; unticking it keeps the value, and the JSON is unchanged when nothing is edited.
- Websocket: `rituals/stats` takes `granularity` (`week` or `day`) and `days`; `rituals/today` takes `offset` (1 = tomorrow); `rituals/session` gives `instructions` and `minutes`.
- User guide and README updated.

### Requirements
- Home Assistant **2026.3** or newer.
