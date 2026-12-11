Rituals **0.17.0** : **supersets et circuits par tours** dans la séance guidée. Rien à faire de votre côté : programmes et historique sont inchangés.

### Nouveautés
1. **Un plan calculé par Home Assistant.** La séance guidée montre maintenant une série par écran. Un superset ou un circuit se fait par tours (A1 série 1, A2 série 1, repos, A1 série 2…) ; un bloc single reste exercice par exercice. Chaque écran indique le bloc et le tour (*Bloc A · Tour 2/3*) et des points pour les séries faites du bloc.
2. **Le repos au bon moment.** Après le dernier exercice de chaque tour (repos du bloc, sinon du programme), avec un minuteur qui démarre tout seul, la suite, *Passer le repos* et *+15 s* ; dans un tour, *Enchaînez : A2 …*. Une vibration ou un son à la fin si le navigateur le permet.
3. **Un compteur par série**, pré-rempli avec la même série de la séance précédente, sinon la série précédente, sinon le bas de la plage ; un minuteur d'effort pour les exercices `time`. *Passer cette série* en plus de *Passer cet exercice* ; *Précédent* garde les valeurs.
4. **Récapitulatif avant l'enregistrement** : toutes les séries, modifiables, puis *Enregistrer la séance*.
5. **Déroulé de la séance** dans l'écran d'introduction : *Par tours* ou *Exercice par exercice*, mémorisé sur l'appareil.
6. **L'écran reste allumé** pendant la séance (Screen Wake Lock). Fermer demande confirmation avant de perdre les séries ; une séance non enregistrée peut être reprise dans l'heure.

### Changements
- `rituals/session` renvoie `plan` et `plan_by_exercise` ; `log_session` et l'historique sont inchangés.
- Guide utilisateur : nouvelle section *Supersets et circuits*. README mis à jour.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
