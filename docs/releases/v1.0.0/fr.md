Rituals **1.0.0** : la première version majeure, avec deux corrections de notifications. Rien à faire de votre côté.

### Nouveautés
1. **Rituals 1.0.** Tout ce qui a été construit depuis la 0.12 (consignes Markdown, éditeur visuel de programme, stock des prises, statistiques, variantes de niveau, notes de programme, onglet Lendemain, séances par tours) passe en version 1.0. Les formats (programmes, historique, export) sont stables.

### Changements
- **Les rappels ne s'accumulent plus.** Un élément resté sans réponse après ses propres rappels et relances est listé une fois de plus avec le rappel du rituel suivant, puis sort de la notification. Avant, chaque élément ignoré restait jusqu'à la fin de la journée, et la notification devenait une longue liste. L'élément reste ouvert dans le panneau et la liste de tâches, et compte comme manqué en fin de journée.
- **« Tout fait » ne fait plus revenir la notification.** Fait sur plusieurs lignes les ferme toutes, puis met le téléphone à jour une seule fois. Avant, la notification pouvait revenir aussitôt avec les éléments les plus récents.
- Guide utilisateur : version 1.0, et comment les éléments en retard sortent de la notification.
- Les releases partent seules quand une pull request mergée change la version dans `manifest.json` (README).

### Prérequis
- Home Assistant **2026.3** ou plus récent.
