Rituals **0.17.0**: **Supersätze und Zirkel in Runden** in der geführten Einheit. Nichts zu tun: Programme und Verlauf bleiben unverändert.

### Neu
1. **Ein von Home Assistant berechneter Plan.** Die geführte Einheit zeigt jetzt einen Satz pro Bildschirm. Ein Superset oder Zirkel läuft in Runden (A1 Satz 1, A2 Satz 1, Pause, A1 Satz 2…); ein single-Block bleibt Übung für Übung. Jeder Bildschirm zeigt Block und Runde (*Block A · Runde 2/3*) und Punkte für die erledigten Sätze des Blocks.
2. **Pause zur richtigen Zeit.** Nach der letzten Übung jeder Runde (Blockpause, sonst Programmpause), mit einem Timer, der von selbst startet, dem Nächsten, *Pause überspringen* und *+15 s*; innerhalb einer Runde *Weiter: A2 …*. Am Ende eine Vibration oder ein Ton, wenn der Browser es erlaubt.
3. **Ein Zähler pro Satz**, vorausgefüllt mit demselben Satz der letzten Einheit, sonst dem vorigen Satz, sonst dem unteren Ende des Bereichs; ein Belastungs-Timer für `time`-Übungen. *Diesen Satz überspringen* zusätzlich zu *Übung überspringen*; *Zurück* behält die Werte.
4. **Übersicht vor dem Speichern**: alle Sätze, bearbeitbar, dann *Einheit speichern*.
5. **Ablauf der Einheit** im Einführungsbildschirm: *In Runden* oder *Übung für Übung*, auf dem Gerät gespeichert.
6. **Der Bildschirm bleibt an** während der Einheit (Screen Wake Lock). Schließen fragt nach, bevor Sätze verloren gehen; eine nicht gespeicherte Einheit lässt sich innerhalb einer Stunde fortsetzen.

### Änderungen
- `rituals/session` liefert `plan` und `plan_by_exercise`; `log_session` und der Verlauf sind unverändert.
- Benutzerhandbuch: neuer Abschnitt *Supersätze und Zirkel*. README aktualisiert.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
