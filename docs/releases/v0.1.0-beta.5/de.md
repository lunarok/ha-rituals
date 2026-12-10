Rituals Beta 5: **Korrekturen und Ergänzungen nach dem ersten Praxistest**. Bestehende Rituale funktionieren weiter, ohne sie neu anzulegen.

### Korrekturen
1. **Nichts vor der Erstellung eines Rituals.** Ein am Nachmittag erstelltes Ritual führt die Uhrzeiten vom Morgen nicht mehr als offen, zählt sie nicht als verpasst und sendet keine nachgeholten Erinnerungen. Ein Ritual *N-mal pro Woche*, das während der Woche erstellt wird, hat in dieser Woche ein anteiliges Ziel (`ceil(Ziel × verbleibende Tage / 7)`), und der erste Tag eines Rituals *N-mal pro Tag* zählt nie als verpasst. Ein mit dem Schalter *Aktiv* pausierter Zeitraum zählt ebenfalls nie als verpasst. Mit einer früheren Version erstellte Rituale beginnen bei ihrer frühesten gespeicherten Erledigung, sonst beim Update.
2. **Reine Orientierungspunkte.** *Nicht verfolgt* + Profil *Keine* ist jetzt erlaubt: Das Ritual erscheint im Kalender und, abgeschwächt, im Panel, ohne Benachrichtigung, To-do-Eintrag oder Zählung.
3. **Richtzeit der Quoten** im Panel und auf der Karte: `~17:00` bei einer Wochenquote, die nächste Erinnerung bei einer Tagesquote.
7. **`via_device` veraltet.** Die Geräte der Rituale werden jetzt per Geräte-ID mit der Person verknüpft: keine Warnung mehr im Protokoll (Entfernung in Home Assistant 2027.8 geplant).

### Ergänzungen
4. **Programme:** optional `rest_seconds` pro Block und pro Übung (Übung > Block > Programm; in einem Superset oder Zirkel kommt die Pause nach der letzten Übung der Runde) und `"per_side": true` für einseitige Übungen: Der geführte Modus fragt links und rechts ab, `rituals.log_session` akzeptiert `[links, rechts]` pro Satz, und die doppelte Progression folgt der schwächeren Seite. Feste Wiederholungen (`min` = `max`) erhöhen die Last nach `sessions_at_top` Einheiten am Maximum.
5. **Verankerte Uhrzeiten:** *Jeden Tag* und *Einige Wochentage* können einer Entität mit Zeitstempel folgen (Zeitstempel-Sensor, `sun.sun` mit `next_rising`…), mit Versatz in Minuten und Ersatzuhrzeit. Erledigungen verschieben sich nicht, wenn sich der Anker bewegt; der Sensor für die nächste Fälligkeit zeigt die Anker.
6. **Eskalation der Wochenquoten:** Option *Nachdrücklich erinnern, wenn die Woche knapp wird*. Sobald die verbleibenden Tage nach heute nicht mehr sind als die verbleibenden Male (1 von 3 am Freitag), nutzt die Erinnerung des Tages das Profil *Nachdrücklich*, und das Panel zeigt „noch 2 in 3 Tagen“.
8. **Wochenbilanz:** `sensor.rituals_<person>_week` erhält `rituals` (erledigt, fällig, übersprungen, verpasst und Serie pro Ritual), `sessions`, `period_start` und `period_end`; neu ist `sensor.rituals_<person>_last_week`, eingefroren auf die Vorwoche, für eine Bilanz am Montag. Orientierungspunkte und reine Erinnerungen sind ausgenommen.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer. Laden Sie nach dem Update die Seite neu (oder leeren Sie den Cache der Companion-App).
