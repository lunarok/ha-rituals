Rituals **1.1.0**: Assist und KI-Agenten können Ihre Rituale jetzt per Name abhaken, überspringen, verschieben und abfragen.

### Neu
1. **Per Sprache und Chat.** Fünf Intents: ein Ritual abhaken, überspringen, verschieben, den Vorrat einer Einnahme auffüllen und fragen, was heute noch offen ist, was morgen geplant ist oder wie es mit einem Ritual steht (Zustand, Serie, nächster Termin, Vorrat). Antworten auf Deutsch, Englisch, Französisch, Spanisch und Indonesisch.
2. **KI-Agenten** (Konversationsagenten mit der Assist-API, MCP-Server) erhalten sie als Werkzeuge, sobald die Rituals-Aufgabenliste einer Person unter *Sprachassistenten* freigegeben ist. Ohne Person in der Anfrage kommt die Person des sprechenden Benutzers zuerst.
3. **Eingebauter Assist-Agent**: fertige Beispielsätze in `docs/custom_sentences/<lang>/rituals.yaml`, zum Kopieren nach `<config>/custom_sentences/<lang>/`.
4. **Neue Ritual-Option *Sprachassistenten und KI-Agenten*** (standardmäßig an): ausschalten, um ein Ritual, etwa ein Medikament, von den Intents fernzuhalten.

### Änderungen
- Benutzerhandbuch: neuer Abschnitt „Assist und KI-Agenten“.
- Keine Änderung an bestehenden Ritualen: Sie bleiben erreichbar, bis Sie die Option ausschalten.

### Voraussetzungen
- Home Assistant **2026.3** oder neuer.
