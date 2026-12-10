Rituals Beta 4: **Seitenleisten-Panel und Dashboard-Karte**.

### Seitenleisten-Panel
Ein Eintrag **Rituale** in der Seitenleiste für alle Benutzer: Jede Person sieht ihre eigene, Administratoren können zwischen Personen wechseln.
- **Heute**: die Tagesliste mit Erledigt, Überspringen, Verschieben und Rückgängig; tippen Sie auf ein Ritual für Dosis, Anleitung, Link und Timer.
- **Woche**: ein Raster Ritual × Tag mit dem Zustand jedes Vorkommens und den Wochenquoten.
- **Trainings**: geführter Modus (auch über *Erledigt* in der Zeile eines Trainings), eine Übung nach der anderen: Wiederholungen pro Satz mit − / +, Pausentimer, Übung überspringen, vorgeschlagene Steigerung annehmen oder ablehnen, Verlauf der Last. Programm importieren und herunterladen.
- **Verlauf**: die letzten 7 bis 365 Tage und der JSON-Export.
- Sofortige Aktualisierung, wenn ein Ritual anderswo abgehakt wird.

### Dashboard-Karte
`custom:rituals-card` zeigt die Rituale des Tages mit ihren Schaltflächen und eine Verknüpfung zum Panel. Keine Ressource nötig: Sie ist in der Kartenauswahl.

### Benachrichtigungen
Die Schaltfläche *Öffnen* führt jetzt zum Panel, direkt zum Ritual, wenn die Benachrichtigung nur eines zeigt.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer. Laden Sie nach dem Update die Seite neu (oder leeren Sie den Cache der Companion-App), um das Panel zu laden.
