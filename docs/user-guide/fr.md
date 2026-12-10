# Rituals : guide d'utilisation

> **État :** version 0.1 (bêta). Les programmes de séance, le panneau
> latéral et la carte de tableau de bord arrivent dans les versions
> suivantes. Ce guide est mis à jour à chaque version.

## Ce que fait l'intégration

Rituals suit les petites choses que vous voulez faire régulièrement : les
**prises** (compléments, traitements), les **séances** de renforcement et
les **activités** (respiration, étirements, marche…). Elle vous le rappelle
au bon moment, dans une seule notification, et tient le compte de ce qui a
été fait, sauté ou manqué.

Chaque rituel produit des **occurrences** datées. Une occurrence est *à
faire*, *faite*, *reportée*, *sautée* ou *manquée* (une fois sa journée
passée, ou sa semaine pour un quota hebdomadaire).

## Premiers pas

### Ajouter une personne

*Paramètres → Appareils et services → Ajouter une intégration → Rituals*,
puis choisissez une personne (`person.*`). Chaque personne du foyer a sa
propre entrée, avec ses rituels, ses notifications et son historique.

Ouvrez ensuite *Configurer* sur l'entrée de la personne pour choisir le
**service de notification** (son app compagnon) et les réglages des
rappels.

### Ajouter un rituel

Sur l'entrée de la personne, *Ajouter un rituel*. Trois étapes :

1. nom, type, rythme, profil de relance et *Suivre la réalisation* ;
2. horaires : heures, jours ou nombre de fois, selon le rythme ;
3. détails : dose et consigne pour une prise, durée et lien (audio guidé,
   vidéo) pour une activité.

Chaque rituel est un appareil avec ses propres entités. *Modifier le
rituel* le change à tout moment.

## Types et rythmes

Un rituel combine un **type** (quoi) et un **rythme** (quand).

| Rythme | Exemple | Rappels |
|---|---|---|
| Tous les jours | 08:00 et 19:00 | à chaque heure |
| Certains jours de la semaine | lundi, mercredi, vendredi à 18:00 | à chaque heure, ces jours-là |
| N fois par jour | 3 fois, sans horaire fixe | aux heures de rappel facultatives |
| N fois par semaine | 3 fois, jours au choix | à l'heure de rappel, les jours pas encore faits |

Pour *N fois par jour* et *N fois par semaine*, l'occurrence est un
compteur (0…N) pour la journée ou la semaine.

## Profils de relance et suivi

| Profil | Notification | Relances |
|---|---|---|
| Aucun | non | non |
| Simple | oui | non |
| Insistant | oui | oui (15 et 45 min par défaut) |
| Nuit | oui, sans son | non |

**Suivre la réalisation** décide si le rituel compte :

- *activé* : le rituel figure dans la liste du jour, a un bouton *Fait*, et
  une occurrence sautée compte comme **non faite** dans les taux et les
  séries ;
- *désactivé* : simple rappel. Il apparaît une fois dans la notification et
  disparaît à la mise à jour suivante ; il n'y a rien à cocher et il n'est
  jamais compté.

Un rituel sans rappel ni suivi ne ferait rien : le formulaire le refuse.

## Notifications

Rituals garde **au plus une notification** par personne sur le téléphone.
Quand quelque chose est dû, la notification liste tout ce qui est dû
maintenant, y compris ce qui tombe dans la **fenêtre de regroupement**
(5 min par défaut) et ce qui est en cours de relance. Chaque nouveau rappel
**remplace** la notification au lieu d'en ajouter une. Cocher un élément,
où que ce soit, la met à jour **sans son**, ou la retire s'il ne reste
rien.

### Boutons

- Plusieurs éléments : *Tout fait*, *Reporter*, *Ouvrir*.
- Un seul élément : *Fait*, *Reporter*, *Sauter*.

La durée du report se règle dans les options de la personne (30 min par
défaut). *Ouvrir* affiche la liste du jour de la personne.

### Horaires calmes et confidentialité

Les rappels qui tombent pendant les **horaires calmes** sont reportés à
leur fin, regroupés dans une seule notification. *Masquer le détail sur
l'écran verrouillé* rend la notification privée sur Android : le contenu
s'affiche une fois le téléphone déverrouillé.

## Entités

| Entité | Contenu |
|---|---|
| `todo.rituals_<personne>` | liste du jour : cocher un élément le marque fait |
| `calendar.rituals_<personne>` | occurrences passées et à venir |
| `sensor.rituals_<personne>_today` | taux de réalisation du jour, avec les listes à faire et faites |
| `sensor.rituals_<personne>_week` | taux de réalisation de la semaine, avec les quotas hebdomadaires |
| par rituel | prochaine échéance, série, interrupteur *Actif* pour le mettre en pause |

## Services

| Service | Effet |
|---|---|
| `rituals.complete` | marque comme fait |
| `rituals.skip` | saute |
| `rituals.snooze` | reporte le rappel (minutes) |

Chaque service cible une occurrence (`occurrence_id`, l'uid de l'élément de
liste), un rituel (son appareil : l'occurrence en cours) ou une personne
(tout ce qui est dû maintenant).

## Questions

**Est-ce le diffuseur de parfum Rituals ?** Non. C'est l'intégration
*Rituals Perfume Genie* (`rituals_perfume_genie`) ; les deux peuvent être
installées côte à côte.

**Que devient mon historique ?** Les occurrences sont conservées un an par
défaut (*Conservation de l'historique des occurrences* dans les options) ;
les séances seront toujours conservées.
