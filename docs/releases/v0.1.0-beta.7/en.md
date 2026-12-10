Rituals beta 7: **a grouped notification that says when and validates only what is due**. Nothing to do on your side.

### Fixes
1. **The title shows the time of the reminder that triggered it**, not the time of the oldest item. Lines are ordered: due now, then follow-ups *(reminder)*, then quotas *(1/3 this week)*. An item still pending from earlier keeps its own time on its line *(since 12:00)*.
2. **A quota no longer rides along.** A *N per week* or *N per day* ritual is added to the notification only at its own reminders (hint time, follow-ups, end-of-week escalation), not each time another ritual is reminded.
3. **All done validates only what is due now** (the current reminder and its follow-ups). The label says *All done* only when every listed item will be ticked; otherwise the buttons name what they tick.
4. After *All done* or *Snooze*, the update is silent and does not come back with the items that were not due. Landmarks never appear in the notification.

### Changes
- Buttons (Android shows at most three):
  - one item: *Done*, *Snooze*, *Skip*;
  - several items all due now: *All done*, *Snooze*, *Open*;
  - two items not both due now: *✓ name* for each, and *Open*;
  - more items: *✓ name* (or *✓ N*) for what is due now, *Snooze*, *Open*.
- User guide: *Notifications › Buttons* describes the title, the order of lines and the buttons.

### Requirements
- Home Assistant **2026.3** or newer.
