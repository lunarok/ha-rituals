# Rituals: Benutzerhandbuch

> **Stand:** Version 0.1 (Beta). Trainingsprogramme, das Seitenleisten-Panel
> und die Dashboard-Karte folgen in späteren Versionen. Dieses Handbuch wird
> mit jeder Version aktualisiert.

## Was die Integration macht

Rituals begleitet die kleinen Dinge, die Sie regelmäßig tun möchten:
**Einnahmen** (Nahrungsergänzung, Behandlungen), **Trainingseinheiten** und
**Aktivitäten** (Atmen, Dehnen, Gehen…). Sie erinnert Sie zur richtigen
Zeit, in einer einzigen Benachrichtigung, und zählt, was erledigt,
übersprungen oder verpasst wurde.

Jedes Ritual erzeugt datierte **Vorkommen**. Ein Vorkommen ist *offen*,
*erledigt*, *verschoben*, *übersprungen* oder *verpasst* (sobald sein Tag
vorbei ist, bei einem Wochenziel seine Woche).

## Erste Schritte

### Person hinzufügen

*Einstellungen → Geräte & Dienste → Integration hinzufügen → Rituals*, dann
eine Person wählen (`person.*`). Jede Person im Haushalt hat einen eigenen
Eintrag mit eigenen Ritualen, Benachrichtigungen und eigenem Verlauf.

Öffnen Sie dann *Konfigurieren* am Eintrag der Person, um den
**Benachrichtigungsdienst** (ihre Companion-App) und die Einstellungen der
Erinnerungen zu wählen.

### Ritual hinzufügen

Am Eintrag der Person *Ritual hinzufügen*. Drei Schritte:

1. Name, Typ, Rhythmus, Erinnerungsprofil und *Erledigung verfolgen*;
2. Zeitplan: Uhrzeiten, Tage oder Anzahl, je nach Rhythmus;
3. Details: Dosis und Hinweise für eine Einnahme, Dauer und Link
   (geführtes Audio, Video) für eine Aktivität.

Jedes Ritual ist ein Gerät mit eigenen Entitäten. *Ritual bearbeiten*
ändert es jederzeit.

## Typen und Rhythmen

Ein Ritual verbindet einen **Typ** (was) und einen **Rhythmus** (wann).

| Rhythmus | Beispiel | Erinnerungen |
|---|---|---|
| Jeden Tag | 08:00 und 19:00 | zu jeder Uhrzeit |
| Bestimmte Wochentage | Montag, Mittwoch, Freitag um 18:00 | zu jeder Uhrzeit, an diesen Tagen |
| N-mal pro Tag | 3-mal, ohne feste Uhrzeit | zu den optionalen Erinnerungszeiten |
| N-mal pro Woche | 3-mal, flexible Tage | zur Erinnerungszeit, an Tagen ohne Erledigung |

Bei *N-mal pro Tag* und *N-mal pro Woche* ist das Vorkommen ein Zähler
(0…N) für den Tag oder die Woche.

## Erinnerungsprofile und Verfolgung

| Profil | Benachrichtigung | Nachfassen |
|---|---|---|
| Keine | nein | nein |
| Einfach | ja | nein |
| Beharrlich | ja | ja (standardmäßig nach 15 und 45 Min.) |
| Nacht | ja, ohne Ton | nein |

**Erledigung verfolgen** entscheidet, ob das Ritual zählt:

- *ein*: das Ritual steht in der Tagesliste, hat eine Schaltfläche
  *Erledigt*, und ein übersprungenes Vorkommen zählt in Quoten und Serien
  als **nicht erledigt**;
- *aus*: eine reine Erinnerung. Sie erscheint einmal in der
  Benachrichtigung und verschwindet bei der nächsten Aktualisierung; es gibt
  nichts abzuhaken, und sie wird nie gezählt.

Ein Ritual ohne Erinnerung und ohne Verfolgung würde nichts tun: das
Formular lehnt es ab.

## Benachrichtigungen

Rituals hält **höchstens eine Benachrichtigung** pro Person auf dem Telefon.
Wenn etwas fällig ist, listet sie alles auf, was jetzt fällig ist,
einschließlich dessen, was innerhalb des **Gruppierungsfensters**
(standardmäßig 5 Min.) fällig wird, und offener Einträge, an die erneut
erinnert wird. Jede neue Erinnerung **ersetzt** die Benachrichtigung, statt
eine weitere hinzuzufügen. Ein abgehakter Eintrag, egal wo, aktualisiert sie
**ohne Ton** oder entfernt sie, wenn nichts mehr übrig ist.

### Schaltflächen

- Mehrere Einträge: *Alles erledigt*, *Später*, *Öffnen*.
- Ein Eintrag: *Erledigt*, *Später*, *Überspringen*.

Die Dauer von *Später* wird in den Optionen der Person eingestellt
(standardmäßig 30 Min.). *Öffnen* zeigt die Tagesliste der Person.

### Ruhezeit und Privatsphäre

Erinnerungen in der **Ruhezeit** werden auf deren Ende verschoben und in
einer Benachrichtigung gebündelt. *Details auf dem Sperrbildschirm
ausblenden* macht die Benachrichtigung unter Android privat: der Inhalt
erscheint erst nach dem Entsperren.

## Entitäten

| Entität | Inhalt |
|---|---|
| `todo.rituals_<person>` | Tagesliste: Abhaken markiert einen Eintrag als erledigt |
| `calendar.rituals_<person>` | vergangene und kommende Vorkommen |
| `sensor.rituals_<person>_today` | Erledigungsquote des Tages, mit den Listen offener und erledigter Einträge |
| `sensor.rituals_<person>_week` | Erledigungsquote der Woche, mit den Wochenzielen |
| pro Ritual | nächste Fälligkeit, Serie, Schalter *Aktiv* zum Pausieren |

## Dienste

| Dienst | Wirkung |
|---|---|
| `rituals.complete` | markiert als erledigt |
| `rituals.skip` | überspringt |
| `rituals.snooze` | verschiebt die Erinnerung (Minuten) |

Jeder Dienst zielt auf ein Vorkommen (`occurrence_id`, die UID des
Listeneintrags), ein Ritual (sein Gerät: das aktuelle Vorkommen) oder eine
Person (alles, was jetzt fällig ist).

## Fragen

**Ist das der Duftzerstäuber von Rituals?** Nein. Das ist die Integration
*Rituals Perfume Genie* (`rituals_perfume_genie`); beide können
nebeneinander installiert werden.

**Was passiert mit meinem Verlauf?** Vorkommen werden standardmäßig ein Jahr
aufbewahrt (*Verlauf der Vorkommen aufbewahren* in den Optionen);
Trainingseinheiten werden immer aufbewahrt.
