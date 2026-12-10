Rituals **0.16.0**: **Programmnotizen, ein Reiter Morgen und vollständigere Statistiken**. Nichts zu tun: bestehende Programme bleiben gültig.

### Neu
1. **Programm- und Blocknotizen.** Ein Programm kann `notes` und ein Block eine `note` haben (Markdown, optional). Die geführte Einheit beginnt jetzt mit einem Einführungsbildschirm: Programmname, Notizen, Anleitung des Rituals, Zusammenfassung (Blöcke · Übungen · ~Minuten) und *Starten*. Die Schaltfläche ⓘ zeigt die Notizen während der Einheit erneut, und die Notiz eines Blocks erscheint über seiner ersten Übung. Der visuelle Editor hat für jede ein Feld mit Vorschau.
2. **Reiter Morgen.** Zwischen Heute und Woche die Liste des nächsten Tages, nur lesend.
3. **Reiter Einheiten.** Jede Einheit zeigt ihre Programmnotizen (lang: eingeklappt) und eine Tabelle der aktuellen Lasten mit den Einheiten am Maximum, dazu einen Link zu den Kurven.
4. **Statistik.** Alle verfolgten Rituale werden aufgeführt, auch ohne bisher Fälliges. Zeiträume vor der Erstellung eines Rituals sind schraffiert und zählen nicht mehr. Neue Ansicht *Letzte 30 Tage*: ein Balken pro Tag, der Wert des Tagessensors am Ende jedes Tages.

### Änderungen
- Editor: *Fest* ist angehakt, wenn Minimum und Maximum einer Übung gleich sind; das Abwählen behält den Wert, und das JSON bleibt unverändert, wenn nichts bearbeitet wird.
- Websocket: `rituals/stats` nimmt `granularity` (`week` oder `day`) und `days`; `rituals/today` nimmt `offset` (1 = morgen); `rituals/session` liefert `instructions` und `minutes`.
- Benutzerhandbuch und README aktualisiert.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
