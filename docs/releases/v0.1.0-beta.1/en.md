First preview of **Rituals**, a habit and wellbeing routine tracker for Home Assistant. This beta lays the foundations: reminders by notification, workout sessions and the sidebar panel come in the next versions.

### Persons and rituals
Add one entry per person (`person.*`), then one **ritual** per subentry: a type (*intake*, *workout session*, *activity*), a rhythm (every day at set times, some weekdays, N times a day without fixed time, N times a week with flexible days), a reminder profile (none, simple, insistent, night) and whether completion is **tracked** (off: a pure reminder, nothing to tick).

### Entities
- `todo.rituals_<person>`: today's list, tick an item to mark it done (works from Assist, tiles and the app).
- `calendar.rituals_<person>`: past and upcoming occurrences.
- `sensor.rituals_<person>_today` and `_week`: completion rates; weekly quotas in the attributes.
- Per ritual: next due time, streak, and an *Active* switch to pause it.

### Services
`rituals.complete`, `rituals.skip`, `rituals.snooze`: by occurrence, by ritual, or for a person (everything due now).

### Not the perfume diffuser
This integration (`rituals`) is unrelated to *Rituals Perfume Genie* (`rituals_perfume_genie`); both can be installed side by side.

### Requirements
- Home Assistant **2026.3** or later (icon shipped with the integration).
- Interface in English and French.
