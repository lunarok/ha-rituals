Rituals **0.15.0**: **schwerere Übungsvarianten**. Nichts zu tun: bestehende Programme bleiben gültig.

### Neu
1. **Eine Stufe kann eine schwerere Variante sein.** In einer `level`-Last kann eine Stufe jetzt ein Objekt mit eigenen `reps`, `instructions` und `media` sein (zum Beispiel Knie-Liegestütze mit 8–15, dann Liegestütze mit 5–10). Jedes Feld ist optional und ersetzt das der Übung, solange diese Stufe die aktuelle Last ist. Einfache Namen und Varianten lassen sich mischen.
2. **Progression pro Variante.** Die doppelte Progression folgt dem Wiederholungsbereich der aktuellen Stufe, und der Vorschlag sagt, mit der nächsten Stufe bei deren Minimum neu zu beginnen.
3. **Geführter Modus und Editor.** Der geführte Modus zeigt Wiederholungen, Anleitung und Medien der aktuellen Stufe und beginnt eine neue Stufe bei ihrem Minimum. Im visuellen Editor öffnet die Schaltfläche neben einer Stufe deren Details.

### Änderungen
- `reps_min` und `reps_max` des Übungssensors folgen der aktuellen Stufe.
- Benutzerhandbuch: neuer Abschnitt zu schwereren Varianten. README aktualisiert.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
