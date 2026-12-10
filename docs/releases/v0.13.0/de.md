Rituals **0.13.0**: **der Vorrat von Einnahmen**. Für eine Einnahme ändert sich nichts, solange ihr Vorrat nicht aktiviert ist.

### Neu
1. **Vorrat einer Einnahme.** In den Details des Rituals: *Vorrat pro Einnahme* (1 Kapsel, 2 Tropfen, 0,5…), eine optionale Einheit und die *Vorratswarnung* (standardmäßig 7 Tage). *Vorrat pro Einnahme* leer lassen, um den Vorrat nicht zu verfolgen.
2. **Auffüllen** im Panel (Dialog des Rituals, *Vorrat*: neue Packung *hinzufügen* oder nach dem Zählen *setzen auf*) oder mit der neuen Aktion `rituals.restock`.
3. **Automatische Zählung.** Jede als erledigt markierte Einnahme verbraucht Vorrat, Rückgängig gibt ihn zurück (auch für *N-mal pro Tag*).
4. **Verbleibende Tage nach dem geplanten Rhythmus** und eine **Warnung bei niedrigem Vorrat**:
   - in der Zeile des Rituals, im Panel und in der Benachrichtigung;
   - mit dem Ereignis `rituals_stock_low`, einmal ausgelöst, für eigene Automationen.
5. **Sensor *Vorrat*** pro Ritual: die Menge, mit `days_left`, `low` und `since` als Attribute.

### Änderungen
- JSON-Export und Diagnosedaten enthalten den Vorrat.
- Anleitung: neuer Abschnitt *Vorrat von Einnahmen*.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
