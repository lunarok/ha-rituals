Rituals Beta 3: **Trainingseinheiten mit doppelter Progression**.

### Programme
Ein Ritual vom Typ *Trainingseinheit* folgt einem JSON-Programm: Blöcke (einzeln, Supersatz, Zirkel) von Übungen, jede mit Sätzen, einem Wiederholungsbereich und einer Last (`weight` in kg oder lb, `level`, `bodyweight`, `time`). Importieren Sie es mit `rituals.import_program`; ein erneuter Import ersetzt es und behält den Verlauf der weiterhin enthaltenen Übungen. Das Format steht im Benutzerhandbuch.

### Erfassung und Steigerung
- `rituals.log_session` erfasst die Wiederholungen jedes Satzes (und die Last, falls sie sich geändert hat) und markiert die Einheit als erledigt, oder als *teilweise*, wenn Sätze fehlen.
- **Doppelte Progression**: Wenn alle Sätze in 2 Einheiten hintereinander das obere Ende des Bereichs erreichen (pro Übung einstellbar), schlägt Rituals die nächste Stufe vor und wieder unten im Bereich zu beginnen. Nie automatisch: antworten Sie mit `rituals.accept_progression`; ein abgelehnter Vorschlag kommt später wieder.
- `rituals.set_load` legt eine Last von Hand fest, mit dem Datum, an dem sie erreicht wurde.
- `rituals.export` exportiert Programme, Trainingsverlauf und Vorkommen (JSON oder CSV).
- Das Ereignis `rituals_progression_proposed` erlaubt einer Automatisierung, Sie über einen Vorschlag zu informieren.

### Entitäten
Ein Sensor pro Übung: aktuelle Last, seit wann, letzte Einheit und vorgeschlagene Steigerung. Der Trainingsverlauf wird nie gelöscht.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer. Einheiten werden über Dienste erfasst, bis das Seitenleisten-Panel kommt.
