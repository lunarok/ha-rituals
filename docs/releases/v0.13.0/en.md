Rituals **0.13.0**: **the stock of intakes**. Nothing changes for an intake until you turn its stock on.

### New
1. **Stock of an intake.** In the ritual's details: *Stock used per take* (1 capsule, 2 drops, 0.5…), an optional unit and *Stock alert* (7 days by default). Leave *Stock used per take* empty not to follow the stock.
2. **Restock** from the panel (ritual dialog, *Stock*: *Add* a new box or *Set to* after counting) or with the new action `rituals.restock`.
3. **Automatic count.** Each take marked done uses the stock, undoing it gives it back (also for *N times a day*).
4. **Days left at the planned rhythm**, and a **low-stock warning**:
   - on the ritual's line in the panel and in the notification;
   - with the event `rituals_stock_low`, fired once, for your own automations.
5. **Sensor *Stock*** per ritual: the quantity, with `days_left`, `low`, `since` as attributes.

### Changes
- The JSON export and the diagnostics include the stock.
- User guide: new section *Stock of intakes*.

### Requirements
- Home Assistant **2026.3** or newer.
