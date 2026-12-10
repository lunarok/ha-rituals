Rituals beta 6: **panel after updates and a calendar that tells what to do**. Nothing to do on your side.

### Fixes
1. **Blank panel or card after an update.** The shared module `rituals-common.js` was loaded without a version, so a browser could keep the old copy and break the new panel. All files are now served under `/rituals_static/<version>/`: every release gets new addresses, and the files can be cached safely. A Lovelace resource added by hand under `/rituals_static/` keeps working for now (deprecated).
2. **Calendar events carry the ritual's content.** The description now holds the dose, the instructions, a summary for a session with a program (blocks, exercises, approximate length) and the link, then a state line in the server language ("To do", "Done at 08:12", "Snoozed until 08:45", "Skipped", "Missed"). Landmarks and reminders only have no state line. Expose `calendar.rituals_<person>` to Assist to ask about your day.

### Changes
- A *N times a week* ritual no longer shows as one event covering the whole week: one event per day at its reminder time (lasting its duration), for the days it was done and, while the target is not reached, today and the days left.

### Requirements
- Home Assistant **2026.3** or newer.
