Rituals Beta 6: **das Panel nach Updates und ein Kalender, der sagt, was zu tun ist**. Sie müssen nichts tun.

### Korrekturen
1. **Leeres Panel oder leere Karte nach einem Update.** Das gemeinsame Modul `rituals-common.js` wurde ohne Version geladen: Ein Browser konnte die alte Kopie behalten und das neue Panel beschädigen. Alle Dateien werden jetzt unter `/rituals_static/<version>/` bereitgestellt: Jede Version erhält neue Adressen, und die Dateien können gefahrlos zwischengespeichert werden. Eine von Hand unter `/rituals_static/` hinzugefügte Lovelace-Ressource funktioniert vorerst weiter (veraltet).
2. **Kalenderereignisse enthalten den Inhalt des Rituals.** Die Beschreibung enthält Dosis, Anleitung, eine Zusammenfassung bei einem Training mit Programm (Blöcke, Übungen, ungefähre Dauer) und den Link, danach eine Zustandszeile in der Sprache des Servers („Offen“, „Erledigt um 08:12“, „Verschoben auf 08:45“, „Übersprungen“, „Verpasst“). Orientierungspunkte und reine Erinnerungen haben keine Zustandszeile. Stellen Sie `calendar.rituals_<person>` für Assist bereit, um nach Ihrem Tag zu fragen.

### Änderungen
- Ein Ritual *N-mal pro Woche* erscheint nicht mehr als ein Ereignis über die ganze Woche, sondern als ein Ereignis pro Tag zu seiner Erinnerungszeit (mit seiner Dauer): an den Tagen, an denen es erledigt wurde, und, solange das Ziel nicht erreicht ist, heute und an den verbleibenden Tagen.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
