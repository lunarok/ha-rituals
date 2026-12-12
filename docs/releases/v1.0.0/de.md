Rituals **1.0.0**: die erste Hauptversion, mit zwei Korrekturen der Benachrichtigungen. Nichts zu tun.

### Neu
1. **Rituals 1.0.** Alles seit 0.12 Gebaute (Markdown-Anleitungen, visueller Programmeditor, Vorrat der Einnahmen, Statistik, Stufenvarianten, Programmnotizen, Reiter Morgen, Einheiten in Runden) ist jetzt Version 1.0. Die Formate (Programme, Verlauf, Export) sind stabil.

### Änderungen
- **Erinnerungen häufen sich nicht mehr an.** Ein Eintrag, der nach seinen eigenen Erinnerungen und Nachfassungen unbeantwortet bleibt, erscheint noch einmal mit der Erinnerung des nächsten Rituals und verlässt dann die Benachrichtigung. Vorher blieb jeder ignorierte Eintrag bis zum Tagesende, und die Benachrichtigung wurde zu einer langen Liste. Der Eintrag bleibt im Panel und in der Aufgabenliste offen und zählt am Tagesende als verpasst.
- **„Alles erledigt“ holt die Benachrichtigung nicht mehr zurück.** Erledigt auf mehreren Zeilen schließt alle und aktualisiert das Telefon nur einmal. Vorher konnte die Benachrichtigung sofort mit den neuesten Einträgen zurückkommen.
- Benutzerhandbuch: Version 1.0, und wie verspätete Einträge die Benachrichtigung verlassen.
- Releases starten von selbst, wenn ein gemergter Pull Request die Version in `manifest.json` ändert (README).

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
