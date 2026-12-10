Rituals bêta 6 : **le panneau après les mises à jour, et un calendrier qui dit quoi faire**. Rien à faire de votre côté.

### Corrections
1. **Panneau ou carte vide après une mise à jour.** Le module commun `rituals-common.js` était chargé sans version : un navigateur pouvait garder l'ancienne copie et casser le nouveau panneau. Tous les fichiers sont désormais servis sous `/rituals_static/<version>/` : chaque version a de nouvelles adresses, et les fichiers peuvent être mis en cache sans risque. Une ressource Lovelace ajoutée à la main sous `/rituals_static/` fonctionne encore pour l'instant (obsolète).
2. **Les événements du calendrier portent le contenu du rituel.** La description contient la dose, les consignes, un résumé pour une séance avec programme (blocs, exercices, durée approximative) et le lien, puis une ligne d'état dans la langue du serveur (« À faire », « Fait à 08:12 », « Reporté à 08:45 », « Passé », « Manqué »). Les repères et les simples rappels n'ont pas de ligne d'état. Exposez `calendar.rituals_<personne>` à Assist pour l'interroger sur votre journée.

### Changements
- Un rituel *N fois par semaine* n'apparaît plus comme un événement couvrant toute la semaine : un événement par jour à son heure de rappel (de la durée du rituel), pour les jours où il a été fait et, tant que l'objectif n'est pas atteint, aujourd'hui et les jours restants.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
