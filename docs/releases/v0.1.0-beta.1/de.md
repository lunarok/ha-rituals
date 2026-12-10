Erste Vorschau von **Rituals**, einem Tracker für Gewohnheiten und Wohlfühlroutinen für Home Assistant. Diese Beta legt die Grundlagen: Erinnerungen per Benachrichtigung, Trainingseinheiten und das Seitenleisten-Panel folgen in den nächsten Versionen.

### Personen und Rituale
Fügen Sie einen Eintrag pro Person hinzu (`person.*`), dann ein **Ritual** pro Untereintrag: ein Typ (*Einnahme*, *Trainingseinheit*, *Aktivität*), ein Rhythmus (jeden Tag zu festen Uhrzeiten, bestimmte Wochentage, N-mal pro Tag ohne feste Uhrzeit, N-mal pro Woche an flexiblen Tagen), ein Erinnerungsprofil (keine, einfach, beharrlich, Nacht) und ob die Erledigung **verfolgt** wird (aus: reine Erinnerung, nichts abzuhaken).

### Entitäten
- `todo.rituals_<person>`: die Tagesliste, Abhaken markiert einen Eintrag als erledigt (über Assist, Kacheln und die App).
- `calendar.rituals_<person>`: vergangene und kommende Vorkommen.
- `sensor.rituals_<person>_today` und `_week`: Erledigungsquoten; Wochenziele in den Attributen.
- Pro Ritual: nächste Fälligkeit, Serie und ein Schalter *Aktiv* zum Pausieren.

### Dienste
`rituals.complete`, `rituals.skip`, `rituals.snooze`: pro Vorkommen, pro Ritual oder für eine Person (alles, was jetzt fällig ist).

### Nicht der Duftzerstäuber
Diese Integration (`rituals`) hat nichts mit *Rituals Perfume Genie* (`rituals_perfume_genie`) zu tun; beide können nebeneinander installiert werden.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer (Symbol wird mit der Integration ausgeliefert).
- Oberfläche auf Englisch und Französisch.
