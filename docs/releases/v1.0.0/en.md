Rituals **1.0.0**: the first major version, with two notification fixes. Nothing to do on your side.

### New
1. **Rituals 1.0.** Everything built since 0.12 (Markdown instructions, visual program editor, stock of intakes, statistics, level variants, program notes, Tomorrow tab, sessions round by round) is now version 1.0. Formats (programs, history, export) are stable.

### Changes
- **Reminders no longer pile up.** An item left unanswered after its own reminders and follow-ups is listed once more with the next ritual's reminder, then leaves the notification. Before, every ignored item stayed until the end of the day, and the notification grew into a long list. The item stays open in the panel and the to-do list, and counts as missed at the end of the day.
- **"All done" no longer brings the notification back.** Done on several lines now closes them all, then updates the phone once. Before, the notification could come back at once with the most recent items.
- User guide: version 1.0, and how late items leave the notification.
- Releases start by themselves when a merged pull request changes the version in `manifest.json` (README).

### Requirements
- Home Assistant **2026.3** or newer.
