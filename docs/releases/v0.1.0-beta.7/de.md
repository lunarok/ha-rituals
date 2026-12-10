Rituals Beta 7: **eine gebündelte Benachrichtigung, die sagt wann, und nur Fälliges bestätigt**. Für Sie ist nichts zu tun.

### Korrekturen
1. **Der Titel zeigt die Uhrzeit der auslösenden Erinnerung**, nicht die des ältesten Eintrags. Reihenfolge der Zeilen: jetzt fällig, dann erneute Erinnerungen *(Erinnerung)*, dann Kontingente *(1/3 diese Woche)*. Ein früher offen gebliebener Eintrag behält seine eigene Uhrzeit *(seit 12:00)*.
2. **Ein Kontingent fährt nicht mehr mit.** Ein Ritual *N-mal pro Woche* oder *N-mal pro Tag* wird nur bei seinen eigenen Erinnerungen hinzugefügt (Richtzeit, erneute Erinnerungen, Eskalation zum Wochenende), nicht bei jeder Erinnerung eines anderen Rituals.
3. **Alles erledigt bestätigt nur, was jetzt fällig ist** (die aktuelle Erinnerung und ihre Wiederholungen). Die Beschriftung lautet nur dann *Alles erledigt*, wenn alle aufgeführten Einträge abgehakt werden; sonst nennen die Schaltflächen, was sie abhaken.
4. Nach *Alles erledigt* oder *Später* erfolgt die Aktualisierung ohne Ton und kommt nicht mit den nicht fälligen Einträgen zurück. Orientierungspunkte erscheinen nie in der Benachrichtigung.

### Änderungen
- Schaltflächen (Android zeigt höchstens drei):
  - ein Eintrag: *Erledigt*, *Später*, *Überspringen*;
  - mehrere Einträge, alle jetzt fällig: *Alles erledigt*, *Später*, *Öffnen*;
  - zwei Einträge, nicht beide jetzt fällig: *✓ Name* für jeden und *Öffnen*;
  - mehr Einträge: *✓ Name* (oder *✓ N*) für das jetzt Fällige, *Später*, *Öffnen*.
- Anleitung: *Benachrichtigungen › Schaltflächen* beschreibt Titel, Zeilenreihenfolge und Schaltflächen.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
