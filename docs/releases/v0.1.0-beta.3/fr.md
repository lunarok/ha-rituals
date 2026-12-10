Rituals bêta 3 : **séances avec double progression**.

### Programmes
Un rituel de type *séance* suit un programme JSON : des blocs (simple, superset, circuit) d'exercices, chacun avec ses séries, sa plage de répétitions et sa charge (`weight` en kg ou lb, `level`, `bodyweight`, `time`). Importez-le avec `rituals.import_program` ; un nouvel import le remplace et garde l'historique des exercices toujours présents. Le format est décrit dans le guide d'utilisation.

### Saisie et progression
- `rituals.log_session` enregistre les répétitions de chaque série (et la charge si elle a changé) et marque la séance faite, ou *partielle* s'il manque des séries.
- **Double progression** : quand toutes les séries atteignent le haut de la plage pendant 2 séances de suite (réglable par exercice), Rituals propose le cran suivant et de repartir du bas de la plage. Jamais automatique : répondez avec `rituals.accept_progression` ; une proposition refusée revient plus tard.
- `rituals.set_load` fixe une charge à la main, avec la date à laquelle elle a été atteinte.
- `rituals.export` exporte les programmes, l'historique des séances et les occurrences (JSON ou CSV).
- L'événement `rituals_progression_proposed` permet à une automatisation de vous prévenir d'une proposition.

### Entités
Un capteur par exercice : charge actuelle, depuis quand, dernière séance et progression proposée. L'historique des séances n'est jamais purgé.

### Prérequis
- Home Assistant **2026.3** ou plus récent. Les séances s'enregistrent par les services en attendant le panneau latéral.
