# Rituals: Benutzerhandbuch

> **Stand:** Version 1.1 (stabil). Dieses Handbuch wird mit jeder Version aktualisiert.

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

1. Name, Typ, Rhythmus, Erinnerungsprofil, *Erledigung verfolgen* und *Sprachassistenten und KI-Agenten*;
2. Zeitplan: Uhrzeiten, Tage oder Anzahl, je nach Rhythmus;
3. Details: Dosis und Hinweise für eine Einnahme, Dauer und Link
   (geführtes Audio, Video) für eine Aktivität.

Jedes Ritual ist ein Gerät mit eigenen Entitäten. *Ritual bearbeiten*
ändert es jederzeit.

### Anleitungen in Markdown

Die Anleitung eines Rituals und die einer Übung in einem Programm verstehen
**Markdown**: Sie erscheinen formatiert im Panel, in der Karte und im
geführten Training und als einfacher Text im Kalender (den auch Assist liest).

- Absätze und einfache Zeilenumbrüche;
- `**fett**` und `*kursiv*`;
- Listen `- Eintrag` und `1. Eintrag`;
- Links `[Text](https://…)`;
- Überschriften `### Titel`;
- Zitate `> Vorsicht…` für einen Warnhinweis.

Bilder und reines HTML werden nicht unterstützt.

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

Ein Ritual beginnt mit seiner Erstellung: Vorkommen davor gibt es nicht,
also wird nichts von früher am Tag aufgeführt oder verpasst. Ein Ritual
*N-mal pro Woche*, das während der Woche erstellt wird, hat in dieser Woche
ein anteiliges Ziel (3 pro Woche, am Donnerstag erstellt: 2). Ein Ritual mit
seinem Schalter *Aktiv* zu pausieren funktioniert genauso: Die Pause wird
nie als verpasst gezählt.

Statt fester Uhrzeiten (oder zusätzlich) können *Jeden Tag* und *Einige
Wochentage* einer **Anker-Entität** mit einem Zeitstempel folgen (einem
Zeitstempel-Sensor oder `sun.sun` mit dem Attribut `next_rising`), mit einem
Versatz in Minuten. Die Uhrzeit folgt der Tageszeit der Entität; hat sie
keine, gilt eine Ersatzuhrzeit.

*N-mal pro Woche* kann **nachdrücklich erinnern, wenn die Woche knapp wird**:
Sobald die verbleibenden Tage nach heute nicht mehr sind als die
verbleibenden Male (1 von 3 am Freitag), nutzt die Erinnerung des Tages das
Profil *Nachdrücklich*, und das Panel zeigt, wie viele noch fehlen.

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

Mit *ausgeschalteter* Verfolgung und dem Profil *Keine* ist das Ritual ein
reiner **Orientierungspunkt**: Es erscheint im Kalender und, abgeschwächt,
im Panel, wird aber nie gemeldet, steht nie in der To-do-Liste und wird nie
gezählt.

## Vorrat von Einnahmen

Eine Einnahme kann ihren **Vorrat** verfolgen: in den Details des Rituals
*Vorrat pro Einnahme* angeben (1 Kapsel, 2 Tropfen, 0,5 für eine halbe
Tablette…), optional die Einheit und die *Vorratswarnung* (standardmäßig
7 Tage). *Vorrat pro Einnahme* leer lassen, um den Vorrat nicht zu
verfolgen.

- Den Vorrat einmal im Panel eintragen (Dialog des Rituals, *Vorrat*:
  *Hinzufügen* einer neuen Packung oder *Setzen auf* nach dem Zählen) oder
  mit `rituals.restock`.
- Jede als erledigt markierte Einnahme verbraucht *Vorrat pro Einnahme*;
  Rückgängig gibt ihn zurück. Solange kein Vorrat eingetragen ist, wird
  nichts abgezogen.
- Die verbleibenden Tage folgen dem Rhythmus (zwei Einnahmen pro Tag
  verbrauchen doppelt so schnell). Erreichen sie die Warnung, zeigt die Zeile
  des Rituals es im Panel und in der Benachrichtigung an, und das Ereignis
  `rituals_stock_low` wird einmal ausgelöst, für eigene Automationen
  (Einkaufsliste, Nachricht…).
- Der Sensor *Vorrat* des Rituals liefert die Menge, mit `days_left` und
  `low` als Attribute.

## Benachrichtigungen

Rituals hält **höchstens eine Benachrichtigung** pro Person auf dem Telefon.
Wenn etwas fällig ist, listet sie alles auf, was jetzt fällig ist,
einschließlich dessen, was innerhalb des **Gruppierungsfensters**
(standardmäßig 5 Min.) fällig wird, und offener Einträge, an die erneut
erinnert wird. Jede neue Erinnerung **ersetzt** die Benachrichtigung, statt
eine weitere hinzuzufügen. Ein abgehakter Eintrag, egal wo, aktualisiert sie
**ohne Ton** oder entfernt sie, wenn nichts mehr übrig ist.

Ein Eintrag, der nach seinen eigenen Erinnerungen (und Nachfassungen)
unbeantwortet bleibt, erscheint noch einmal mit der Erinnerung des
nächsten Rituals, mit seiner Uhrzeit (*seit 08:00*), und verlässt dann
die Benachrichtigung: Erinnerungen häufen sich nicht mehr den ganzen Tag
an. Er bleibt im Panel und in der Aufgabenliste bis zum Tagesende offen
und zählt dann als verpasst.

### Schaltflächen

Der Titel zeigt die Uhrzeit der auslösenden Erinnerung. Die Zeilen
folgen dieser Reihenfolge: was jetzt fällig ist, dann erneute Erinnerungen
*(Erinnerung)*, dann Kontingente *(1/3 diese Woche)*. Ein früher offen
gebliebener Eintrag behält seine eigene Uhrzeit *(seit 12:00)*. Ein Ritual
*N-mal pro Woche* oder *N-mal pro Tag* erscheint nur bei seinen eigenen
Erinnerungen, nie im Schlepptau eines anderen Rituals. Orientierungspunkte
erscheinen nie.

- Ein Eintrag: *Erledigt*, *Später*, *Überspringen*.
- Mehrere Einträge, alle jetzt fällig: *Alles erledigt*, *Später*,
  *Öffnen*.
- Zwei Einträge, nicht beide jetzt fällig (ein verspäteter Eintrag oder
  ein Kontingent): eine Schaltfläche *✓ Name* pro Eintrag und *Öffnen*.
- Mehr Einträge: *✓ Name* (oder *✓ N*) hakt nur ab, was jetzt fällig
  ist, *Später*, *Öffnen*. Verspätete Einträge und Kontingente werden im
  Panel abgehakt.

Android zeigt höchstens drei Schaltflächen. Nach *Alles erledigt* oder
*Später* wird die Benachrichtigung ohne Ton aktualisiert und kommt nicht
mit den übrigen Einträgen zurück. Die Dauer von *Später* wird in den
Optionen der Person eingestellt (standardmäßig 30 Min.). *Öffnen* führt
zum **Rituale-Panel**, direkt zum Ritual, wenn die Benachrichtigung nur
eines zeigt (ein Training öffnet sich im geführten Modus).

### Ruhezeit und Privatsphäre

Erinnerungen in der **Ruhezeit** werden auf deren Ende verschoben und in
einer Benachrichtigung gebündelt. *Details auf dem Sperrbildschirm
ausblenden* macht die Benachrichtigung unter Android privat: der Inhalt
erscheint erst nach dem Entsperren.

## Trainingseinheiten

### Programm

Ein Ritual vom Typ *Trainingseinheit* folgt einem **Programm**: einem
JSON-Dokument mit Blöcken (einzeln, Supersatz, Zirkel) von Übungen. Jede
Übung hat eine Anzahl Sätze, einen Wiederholungsbereich und eine Last.
Importieren Sie es mit `rituals.import_program` (Ziel: das Gerät des
Rituals); ein erneuter Import ersetzt es und behält den Verlauf der Übungen,
die weiterhin enthalten sind.

```json
{"name": "Full body A", "rest_seconds": 90, "blocks": [
  {"id": "A", "type": "superset", "exercises": [
    {"id": "squat", "name": "Squat", "sets": 4, "reps": {"min": 8, "max": 15},
     "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}}]}]}
```

| Lasttyp | Einstellungen | Steigerung |
|---|---|---|
| `weight` | Einheit (kg oder lb), Schritt, Start | + Schritt |
| `level` | geordnete Liste von Stufen, Start | nächste Stufe |
| `bodyweight` | keine | nur Wiederholungen |
| `time` | Schritt in Sekunden, Start | + Schritt (Wiederholungen sind Sekunden) |

Optional: `rest_seconds` an einem Block oder einer Übung (die der Übung hat
Vorrang, dann die des Blocks, dann die des Programms; in einem Superset oder
Zirkel kommt die Pause nach der letzten Übung der Runde), und
`"per_side": true` für eine einseitige Übung: Der geführte Modus fragt links
und rechts ab, und die Steigerung folgt der schwächeren Seite. Feste
Wiederholungen (`"reps": {"min": 12, "max": 12}`) sind erlaubt.

### Schwerere Varianten

Eine `level`-Last kann zu einer **schwereren Variante** der Übung wechseln
(Knie-Liegestütze, dann Liegestütze). Eine Stufe ist dann ein Objekt mit
eigenen `reps`, `instructions` und `media`; jedes ist optional und ersetzt
das der Übung, solange diese Stufe die aktuelle Last ist. Einfache Namen und
Varianten lassen sich mischen, bestehende Programme bleiben gültig.

```json
{"id": "pushups", "name": "Push-ups", "sets": 3, "reps": {"min": 8, "max": 15},
 "load": {"type": "level", "levels": [
   "Knee push-ups",
   {"name": "Push-ups", "reps": {"min": 5, "max": 10},
    "instructions": "Body straight, chest to the floor."}]}}
```

Die Progression folgt dem Wiederholungsbereich der aktuellen Stufe, und der
Vorschlag sagt, mit der nächsten Stufe bei deren Minimum neu zu beginnen
(hier 5). Der geführte Modus zeigt Wiederholungen, Anleitung und Medien der
aktuellen Stufe. Im Editor öffnet die Schaltfläche neben einer Stufe deren
Details; ein leeres Feld übernimmt das der Übung.

### Notizen

Zwei optionale Markdown-Texte: `notes` am Programm (allgemeine Regeln,
auf dem Einführungsbildschirm der geführten Einheit und im Reiter
Einheiten angezeigt) und `note` an einem Block (über der ersten Übung des
Blocks angezeigt). Der Editor hat für jeden ein Feld.

```json
{"name": "Full body A", "notes": "Bei der Anstrengung ausatmen.",
 "blocks": [{"id": "A", "type": "superset",
   "note": "A1 und A2 abwechseln, Pause nach A2.", "exercises": []}]}
```

### Programm bearbeiten

Im Panel, Reiter **Trainings**, öffnet *Programm* den Editor (*Programm
erstellen* für ein Training ohne Programm). Er hat zwei Reiter:

- **Editor**: Programmname und Standardpause, dann eine Karte pro Block
  (Kennung, Art *einzeln* / *Supersatz* / *Zirkel*, optionale Pause nach der
  letzten Übung der Runde) mit seinen Übungen. Zugeklappt liest sich eine
  Übung wie `A1 · Squat · 3 × 12–15 · 10 kg`; aufgeklappt ändern Sie Sätze,
  Wiederholungen (*Fest* setzt Max auf Min), *pro Seite*, Last (Gewicht:
  Einheit, Schritt, Start; Stufen: bearbeitbare Liste und Startstufe; Zeit:
  Schritt in Sekunden; Körpergewicht), Progression, Pause, Anleitung
  (*Schreiben* / *Vorschau*) und Medium. Pfeile verschieben Blöcke und
  Übungen; Übungen lassen sich duplizieren.
- **JSON**: das Programm als Text, zum Einfügen, Herunterladen oder Laden
  einer Datei. Der Editor lädt nur aus gültigem JSON neu.

Jede Änderung wird von Home Assistant geprüft: Ein Fehler erscheint unter
seinem Feld, und *Speichern* bleibt gesperrt, bis er behoben ist. Vor dem
Speichern listet der Editor auf, was die Änderung für den Verlauf bedeutet:

- eine Übung mit Verlauf entfernt: der Verlauf bleibt erhalten, wird aber
  nicht mehr angezeigt;
- neue Kennung für dieselbe Übung: der Verlauf wird nicht übernommen;
- Startlast geändert, obwohl die Übung schon eine aktuelle Last hat: die
  aktuelle Last bleibt, außer Sie haken *Last … setzen* an;
- aktuelle Stufe aus der Liste entfernt.

Die **Kennung** einer Übung wird beim Anlegen aus ihrem Namen gebildet.
Sobald die Übung einen Verlauf hat, ist sie gesperrt: Verlauf und Last
hängen daran.

### Einheit erfassen

`rituals.log_session` erfasst die Wiederholungen jedes Satzes (und die Last,
falls sie sich geändert hat) und markiert die Einheit als erledigt; sie ist
*teilweise*, wenn Sätze fehlen. Jede Übung erhält einen Sensor: aktuelle
Last, seit wann, letzte Einheit und ob eine Steigerung vorgeschlagen ist.

### Supersätze und Zirkel

Die geführte Einheit folgt einem von Home Assistant berechneten **Plan**:
ein Bildschirm pro Satz, mit einem Zähler (zwei bei `per_side`).

- Ein **Superset** oder **Zirkel** läuft **in Runden**: A1 Satz 1, A2
  Satz 1, Pause, A1 Satz 2, A2 Satz 2, Pause… Ein Block hat so viele
  Runden wie seine Übung mit den meisten Sätzen; eine mit weniger Sätzen
  fällt aus den letzten Runden heraus. Ein **single**-Block läuft Übung
  für Übung, alle Sätze am Stück.
- Die **Pause** kommt nach der letzten Übung jeder Runde (Pause des
  Blocks, sonst des Programms), auch vor dem nächsten Block; innerhalb
  einer Runde folgen die Übungen direkt (*Weiter: A2 …*), außer eine Übung
  hat eine eigene Pause. Der Pausenbildschirm startet von selbst, zeigt
  das Nächste und bietet *Pause überspringen* und *+15 s*; am Ende
  vibriert oder piept das Telefon, wenn der Browser es erlaubt.
- Der Zähler ist **vorausgefüllt** mit demselben Satz der letzten Einheit,
  sonst dem vorigen Satz dieser Einheit, sonst dem unteren Ende des
  Bereichs. Eine `time`-Übung hat einen Belastungs-Timer.
- *Zurück* behält die eingegebenen Werte. *Diesen Satz überspringen*
  lässt einen Satz aus; *Übung überspringen* entfernt ihre restlichen
  Sätze.
- Eine **Übersicht** zeigt alle Sätze vor *Einheit speichern*: dort lässt
  sich jeder Wert korrigieren. Der Verlauf ist derselbe wie Übung für
  Übung.
- Der Einführungsbildschirm bietet den Ablauf (*In Runden* oder *Übung für
  Übung*), auf diesem Gerät gespeichert. Der Bildschirm bleibt während der
  Einheit an; Schließen fragt nach, bevor Sätze verloren gehen, und eine
  nicht gespeicherte Einheit lässt sich innerhalb einer Stunde fortsetzen.

### Doppelte Progression

Jede Übung hat einen Wiederholungsbereich [min, max]. Wenn **alle Sätze** max
in `sessions_at_top` Einheiten hintereinander erreichen (standardmäßig 2),
**schlägt** Rituals die nächste Stufe **vor** (Last + Schritt oder nächste
Stufe) und wieder bei min zu beginnen. Das wird nie von selbst angewendet:
antworten Sie mit `rituals.accept_progression`. Ein abgelehnter Vorschlag
kommt nach derselben Anzahl Einheiten wieder. `rituals.set_load` legt eine
Last von Hand fest. Der Verlauf wird nie gelöscht.

## Panel und Karte

### Seitenleisten-Panel

Der Eintrag **Rituale** in der Seitenleiste steht allen Benutzern offen:
Jede Person sieht ihre eigene (die mit ihrem Home-Assistant-Benutzer
verknüpfte Person), Administratoren können zwischen allen Personen wechseln.
Es hat sechs Reiter:

- **Heute**: die Tagesliste mit *Erledigt*, *Überspringen*, *Verschieben*
  und *Rückgängig*. Tippen Sie auf ein Ritual für die Details: Dosis,
  Anleitung, Link und ein Timer für Aktivitäten mit einer Dauer.
- **Morgen**: die Liste des nächsten Tages, nur lesend, um zu sehen,
  was kommt (eine Einheit zeigt ihren Einführungsbildschirm).
- **Woche**: ein Raster Ritual × Tag mit dem Zustand jedes Vorkommens und
  dem Fortschritt der Wochenquoten; frühere Wochen lassen sich durchblättern.
- **Trainings**: der geführte Modus, ein Satz nach dem anderen (*Erledigt*
  in der Zeile eines Trainings öffnet ihn ebenfalls). Passen Sie
  die Wiederholungen jedes Satzes mit − / + an, starten Sie den Pausentimer,
  überspringen Sie eine Übung, nehmen Sie eine vorgeschlagene Steigerung an
  oder lehnen Sie sie ab und sehen Sie den Verlauf der Last. *Training
  beenden* erfasst es. *Programm* öffnet den
  Programmeditor.
  Eine Einheit öffnet sich mit einem **Einführungsbildschirm**:
  Programmname, Notizen, Anleitung des Rituals, Zusammenfassung (Blöcke ·
  Übungen · ~Minuten) und *Starten*; ⓘ zeigt die Notizen während der
  Einheit erneut, und die Notiz eines Blocks erscheint über seiner ersten
  Übung. Jede Einheitenkarte zeigt die Programmnotizen (lang: eingeklappt)
  und eine Tabelle der aktuellen Lasten mit den Einheiten am Maximum
  (↑: eine Progression wartet).
- **Statistik**: Regelmäßigkeit Woche für Woche (gesamt, dann eine Zeile
  pro Ritual) und die Lastkurve jeder Übung, über 4 bis 52 Wochen.
  Alle verfolgten Rituale werden aufgeführt, auch ohne bisher Fälliges;
  Zeiträume vor der Erstellung eines Rituals sind schraffiert (*noch
  nicht erstellt*) und zählen nicht. *Letzte 30 Tage* zeigt einen Balken
  pro Tag, den Wert des Tagessensors am Ende jedes Tages.
- **Verlauf**: die letzten Tage (7 bis 365) und der JSON-Export.

Alles aktualisiert sich sofort, wenn ein Ritual anderswo abgehakt wird
(Benachrichtigung, To-do-Liste, Automatisierung).

### Dashboard-Karte

Die Karte zeigt die Rituale des Tages mit ihren Schaltflächen und eine
Verknüpfung zum Panel. Keine Ressource nötig: Suchen Sie *Rituals* in der
Kartenauswahl oder verwenden Sie YAML:

```yaml
type: custom:rituals-card
title: Rituals          # optional
entry_id: 0123abcd...   # optional: the viewer's own person by default
hide_closed: false      # optional
```

## Entitäten

| Entität | Inhalt |
|---|---|
| `todo.rituals_<person>` | Tagesliste: Abhaken markiert einen Eintrag als erledigt |
| `calendar.rituals_<person>` | vergangene und kommende Vorkommen |
| `sensor.rituals_<person>_today` | Erledigungsquote des Tages, mit den Listen offener und erledigter Einträge |
| `sensor.rituals_<person>_week` | Erledigungsquote der Woche, mit den Wochenzielen und einer Bilanz pro Ritual und pro Training |
| `sensor.rituals_<person>_last_week` | dasselbe für die Vorwoche, eingefroren: praktisch für eine Bilanz am Montag |
| pro Ritual | nächste Fälligkeit, Serie, Schalter *Aktiv* zum Pausieren |
| pro Einnahme mit Vorrat | Restvorrat, verbleibende Tage, niedrig |
| pro Übung | aktuelle Last, seit wann, vorgeschlagene Steigerung |

## Dienste

| Dienst | Wirkung |
|---|---|
| `rituals.complete` | markiert als erledigt |
| `rituals.skip` | überspringt |
| `rituals.snooze` | verschiebt die Erinnerung (Minuten) |
| `rituals.import_program` | importiert ein Trainingsprogramm |
| `rituals.log_session` | erfasst eine Einheit |
| `rituals.accept_progression` | nimmt eine vorgeschlagene Stufe an oder lehnt sie ab |
| `rituals.set_load` | legt eine Last von Hand fest |
| `rituals.restock` | füllt den Vorrat einer Einnahme auf oder setzt ihn |
| `rituals.export` | exportiert den Verlauf (JSON oder CSV) |

Jeder Dienst zielt auf ein Vorkommen (`occurrence_id`, die UID des
Listeneintrags), ein Ritual (sein Gerät: das aktuelle Vorkommen) oder eine
Person (alles, was jetzt fällig ist).

## Assist und KI-Agenten

Rituals fügt Home Assistant fünf Intents hinzu:

| Intent | Wirkung |
|---|---|
| `RitualsComplete` | hakt ein Ritual per Name ab |
| `RitualsSkip` | überspringt es |
| `RitualsSnooze` | verschiebt seine Erinnerung (Minuten) |
| `RitualsRestock` | fügt dem Vorrat einer Einnahme eine Menge hinzu |
| `RitualsStatus` | was heute noch offen oder morgen geplant ist, der Fortschritt des Tages und die Quote der Woche; mit einem Namen Zustand, Serie, nächster Termin und Vorrat dieses Rituals |

**KI-Agenten** (Konversationsagenten von OpenAI, Anthropic, Ollama… mit der
*Assist*-API sowie der MCP-Server) erhalten sie als Werkzeuge, sobald die
Rituals-Aufgabenliste einer Person unter *Einstellungen →
Sprachassistenten → Freigeben* freigegeben ist. Sonst ist nichts
einzurichten: „Ich habe mein Vitamin D genommen“, „Was ist heute noch zu
tun?“.

**Der eingebaute Assist-Agent** versteht nur seine eigenen Sätze: Kopieren
Sie die Beispieldatei Ihrer Sprache, `custom_sentences/<lang>/rituals.yaml`
im Ordner `docs` des Repositorys, nach `<config>/custom_sentences/<lang>/`
und starten Sie Home Assistant neu. Passen Sie die Sätze nach Belieben an.

Wer und was erreichbar ist:

- die Rituale einer Person nur, wenn ihre Aufgabenliste für den Assistenten
  freigegeben ist;
- ohne Person in der Anfrage kommt die Person des sprechenden Benutzers
  zuerst;
- ein Ritual nur, wenn seine Option *Sprachassistenten und KI-Agenten* an
  ist (Standard). Schalten Sie sie für ein Ritual aus, das Sie von einem
  Cloud-Agenten fernhalten möchten, etwa ein Medikament. Die Option betrifft
  nur die Rituals-Intents: Aufgabenliste und Kalender folgen ihrer eigenen
  Freigabe;
- eine reine Erinnerung (nicht verfolgt) kann verschoben, aber nicht
  abgehakt werden; eine Markierung ist nie erreichbar.

Der Name wird ohne Groß-/Kleinschreibung und Akzente erkannt, und ein Teil
genügt, wenn nur ein Ritual passt.

## Fragen

**Ist das der Duftzerstäuber von Rituals?** Nein. Das ist die Integration
*Rituals Perfume Genie* (`rituals_perfume_genie`); beide können
nebeneinander installiert werden.

**Was passiert mit meinem Verlauf?** Vorkommen werden standardmäßig ein Jahr
aufbewahrt (*Verlauf der Vorkommen aufbewahren* in den Optionen);
Trainingseinheiten werden immer aufbewahrt.

**Kann Assist Fragen zu meinem Tag beantworten?** Ja: Stellen Sie
`calendar.rituals_<person>` für Assist bereit. Jedes Ereignis enthält Dosis,
Anleitung und Link des Rituals (und eine Zusammenfassung bei einem Training
mit Programm), dann seinen Zustand („Offen“, „Erledigt um 08:12“…);
Orientierungspunkte enthalten nur ihre Anleitung. Ein Ritual *N-mal pro
Woche* erscheint als ein Ereignis pro Tag zu seiner Erinnerungszeit: die
Tage, an denen es erledigt wurde, dann heute und die verbleibenden Tage,
solange das Ziel nicht erreicht ist.

**Panel oder Karte bleiben nach einem Update leer.** Jede Version stellt
ihre Dateien unter einer neuen Adresse bereit, und eine während eines
Updates offene Seite zeigt *Rituals wurde aktualisiert* mit einer
Schaltfläche *Neu laden*. Eine von Hand unter `/rituals_static/` angelegte
Dashboard-Ressource funktioniert nicht mehr (die Adresse wurde in 0.12.0
entfernt): eine Reparatur unter *Einstellungen → System → Reparaturen* weist
darauf hin; entfernen Sie die Ressource, die Karte wird automatisch geladen.

**Keine Erinnerung erreicht das Telefon.** Existiert der für eine Person
gewählte Benachrichtigungsdienst nicht mehr (Companion-App entfernt, Telefon
umbenannt), meldet das eine Reparatur: Wählen Sie in den Optionen der Person
den aktuellen Dienst `notify.mobile_app_…`.

**Was einem Fehlerbericht beifügen?** Die Diagnosedaten der Person
(*Einstellungen → Geräte & Dienste → Rituals → ⋮ → Diagnosedaten
herunterladen*). Namen, Dosen, Anleitungen und Links werden geschwärzt.
