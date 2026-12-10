Rituals beta 3: **workout sessions with double progression**.

### Programs
A *workout session* ritual follows a JSON program: blocks (single, superset, circuit) of exercises, each with sets, a rep range and a load (`weight` in kg or lb, `level`, `bodyweight`, `time`). Import it with `rituals.import_program`; importing again replaces it and keeps the history of the exercises still there. See the user guide for the format.

### Logging and progression
- `rituals.log_session` records the reps of each set (and the load if it changed) and marks the session done, or *partial* when sets are missing.
- **Double progression**: when every set reaches the top of the range for 2 sessions in a row (adjustable per exercise), Rituals proposes the next step and to start again from the bottom of the range. Never automatic: answer with `rituals.accept_progression`; a refused proposal comes back later.
- `rituals.set_load` sets a load by hand, with the date it was reached.
- `rituals.export` exports programs, session history and occurrences (JSON or CSV).
- The event `rituals_progression_proposed` lets an automation tell you about a proposal.

### Entities
One sensor per exercise: current load, since when, last session and proposed progression. Session history is never purged.

### Requirements
- Home Assistant **2026.3** or later. Sessions are logged with services until the sidebar panel arrives.
