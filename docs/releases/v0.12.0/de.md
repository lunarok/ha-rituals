Rituals **0.12.0**, die erste stabile Version: **Anleitungen in Markdown, ein visueller Programmeditor und Hilfe, wenn etwas nicht stimmt**. Änderungen seit 0.1.0-beta.7.

### Neu
1. **Anleitungen in Markdown.** Die Anleitung eines Rituals und einer Übung erscheint formatiert im Panel, in der Karte und im geführten Training: fett, kursiv, Listen, Links, Überschriften und Zitate. Der Kalender (und Assist) erhält sauberen Text: `**Squat**` wird zu `Squat`, ein Link zu `Text (URL)`. Das Feld *Anleitung* im Formular weist darauf hin.
2. **Visueller Programmeditor.** Im Reiter **Trainings** öffnet *Programm* einen Editor: Blöcke (Art, Pause), Übungen (Sätze, Wiederholungen, pro Seite, Last und Stufen, Progression, Pause, Anleitung mit Vorschau, Medium), per Pfeil verschoben, dupliziert oder entfernt. Das JSON bleibt in einem zweiten Reiter verfügbar (einfügen, herunterladen, Datei laden). Jede Änderung wird von Home Assistant geprüft: Fehler erscheinen unter ihrem Feld und sperren *Speichern*; vor dem Speichern zeigt der Editor die Folgen für den Verlauf (Übung entfernt, neue Kennung, Startlast geändert trotz aktueller Last, aktuelle Stufe entfernt) und kann die neue Last setzen. Ein Training ohne Programm bietet *Programm erstellen* an.
3. **Update-Hinweis.** Ein während eines Updates offenes Panel oder eine Karte zeigt *Rituals wurde aktualisiert* mit *Neu laden*.
4. **Diagnosedaten** (Namen, Dosen, Anleitungen und Links geschwärzt) und **Reparaturen**: Benachrichtigungsdienst einer Person nicht gefunden, veraltete Dashboard-Ressource.

### Änderungen
- Die Adresse ohne Version `/rituals_static/` entfällt (veraltet seit 0.1.0-beta.6). Zeigt eine Dashboard-Ressource noch dorthin, bittet eine Reparatur, sie zu entfernen: die Karte wird automatisch geladen.
- README: Bildschirmfotos. Anleitung: *Anleitungen in Markdown*, *Programm bearbeiten* und die neuen Fragen.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
