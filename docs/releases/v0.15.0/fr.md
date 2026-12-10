Rituals **0.15.0** : **des variantes d'exercices plus dures**. Rien à faire de votre côté : les programmes existants restent valables.

### Nouveautés
1. **Un niveau peut être une variante plus dure.** Dans une charge `level`, un niveau peut maintenant être un objet avec ses propres `reps`, `instructions` et `media` (par exemple pompes sur les genoux à 8–15, puis pompes à 5–10). Chaque champ est facultatif et remplace celui de l'exercice tant que ce niveau est la charge actuelle. Noms simples et variantes peuvent se mélanger.
2. **Progression par variante.** La double progression suit la plage de répétitions du niveau actuel, et la proposition indique de repartir du minimum du niveau suivant.
3. **Mode guidé et éditeur.** Le mode guidé affiche les répétitions, consignes et média du niveau actuel, et démarre un nouveau niveau à son minimum. Dans l'éditeur visuel, le bouton à côté d'un niveau ouvre ses détails.

### Changements
- Les attributs `reps_min` et `reps_max` du capteur d'exercice suivent le niveau actuel.
- Guide utilisateur : nouvelle section sur les variantes plus dures. README mis à jour.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
