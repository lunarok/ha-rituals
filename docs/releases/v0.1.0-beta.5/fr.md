Rituals bêta 5 : **corrections et ajouts après le premier test réel**. Les rituels existants restent compatibles, sans les recréer.

### Corrections
1. **Rien avant la création d'un rituel.** Un rituel créé l'après-midi ne liste plus les horaires du matin comme à faire, ne les compte plus comme manqués et n'envoie plus de relances de rattrapage. Un rituel *N fois par semaine* créé en cours de semaine a un objectif proratisé cette semaine-là (`ceil(objectif × jours restants / 7)`), et le premier jour d'un rituel *N fois par jour* n'est jamais manqué. Une période mise en pause avec l'interrupteur *Actif* n'est jamais manquée non plus. Les rituels créés avec une version précédente commencent à leur première réalisation enregistrée, sinon à la mise à jour.
2. **Simples repères.** *Non suivi* + profil *Aucun* est désormais accepté : le rituel apparaît dans le calendrier et, atténué, dans le panneau, sans notification, sans tâche et sans être compté.
3. **Heure indicative des quotas** dans le panneau et la carte : `~17:00` pour un quota hebdomadaire, le prochain rappel pour un quota journalier.
7. **`via_device` obsolète.** Les appareils des rituels sont maintenant liés à la personne par identifiant d'appareil : plus d'avertissement dans le journal (suppression prévue dans Home Assistant 2027.8).

### Ajouts
4. **Programmes :** `rest_seconds` facultatif par bloc et par exercice (exercice > bloc > programme ; dans un superset ou un circuit, le repos vient après le dernier exercice du tour), et `"per_side": true` pour les exercices unilatéraux : le mode guidé demande gauche et droite, `rituals.log_session` accepte `[gauche, droite]` par série, et la double progression suit le côté le plus faible. Les répétitions fixes (`min` = `max`) font monter la charge après `sessions_at_top` séances au maximum.
5. **Horaires ancrés :** *Tous les jours* et *Certains jours* peuvent suivre une entité qui contient un horodatage (capteur horodatage, `sun.sun` avec `next_rising`…), avec un décalage en minutes et une heure de repli. Les réalisations ne bougent pas quand l'ancrage se décale ; le capteur de prochaine échéance affiche les ancrages.
6. **Escalade des quotas hebdomadaires :** option *Insister quand la semaine devient serrée*. Dès que les jours restants après aujourd'hui ne dépassent pas les fois restantes (1 sur 3 le vendredi), le rappel du jour passe au profil *Insistant*, et le panneau affiche « il reste 2 en 3 jours ».
8. **Bilan hebdomadaire :** `sensor.rituals_<personne>_week` gagne `rituals` (fait, dû, sauté, manqué et série par rituel), `sessions`, `period_start` et `period_end` ; nouveau `sensor.rituals_<personne>_last_week`, figé sur la semaine précédente, pour un bilan le lundi. Les repères et simples rappels en sont exclus.

### Prérequis
- Home Assistant **2026.3** ou plus récent. Rechargez la page (ou videz le cache de l'application compagnon) après la mise à jour.
