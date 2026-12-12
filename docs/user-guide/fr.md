# Rituals : guide d'utilisation

> **État :** version 1.1 (stable). Ce guide est mis à jour à chaque version.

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

1. nom, type, rythme, profil de relance, *Suivre la réalisation* et *Assistants vocaux et agents IA* ;
2. horaires : heures, jours ou nombre de fois, selon le rythme ;
3. détails : dose et consigne pour une prise, durée et lien (audio guidé,
   vidéo) pour une activité.

Chaque rituel est un appareil avec ses propres entités. *Modifier le
rituel* le change à tout moment.

### Consignes en Markdown

Les consignes d'un rituel, et celles d'un exercice dans un programme,
acceptent le **Markdown** : elles s'affichent mises en forme dans le panneau,
la carte et la séance guidée, et en texte simple dans le calendrier (qu'Assist
lit aussi).

- paragraphes et sauts de ligne simples ;
- `**gras**` et `*italique*` ;
- listes `- élément` et `1. élément` ;
- liens `[texte](https://…)` ;
- titres `### Titre` ;
- citations `> Attention…` pour un avertissement.

Les images et le HTML brut ne sont pas pris en charge.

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

Un rituel commence à sa création : les occurrences antérieures n'existent
pas, donc rien de plus tôt dans la journée n'est listé ni manqué. Un rituel
*N fois par semaine* créé en cours de semaine a un objectif proratisé cette
semaine-là (3 par semaine créé un jeudi : 2). Mettre un rituel en pause avec
son interrupteur *Actif* fonctionne de la même façon : la période de pause
n'est jamais manquée.

À la place des heures fixes (ou en plus), *Tous les jours* et *Certains
jours* peuvent suivre une **entité d'ancrage** qui contient un horodatage
(un capteur horodatage, ou `sun.sun` avec l'attribut `next_rising`), avec un
décalage en minutes. L'heure suit l'heure du jour de l'entité ; une heure de
repli sert quand l'entité n'en a pas.

*N fois par semaine* peut **insister quand la semaine devient serrée** : dès
que les jours restants après aujourd'hui ne dépassent pas les fois restantes
(1 sur 3 le vendredi), le rappel du jour passe au profil *Insistant*, et le
panneau indique combien il en reste.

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

Suivi *désactivé* et profil *Aucun* : le rituel est un simple **repère**.
Il apparaît dans le calendrier et, atténué, dans le panneau, mais il n'est
jamais notifié, jamais dans la liste de tâches et jamais compté.

## Stock des prises

Une prise peut suivre son **stock** : dans les détails du rituel, renseignez
*Stock utilisé par prise* (1 gélule, 2 gouttes, 0,5 pour un demi-comprimé…),
éventuellement son unité et l'*Alerte de stock* (7 jours par défaut). Laissez
*Stock utilisé par prise* vide pour ne pas suivre le stock.

- Saisissez le stock une fois dans le panneau (fiche du rituel, *Stock* :
  *Ajouter* une nouvelle boîte ou *Fixer à* après comptage) ou avec
  `rituals.restock`.
- Chaque prise marquée faite consomme le *Stock utilisé par prise* ;
  l'annuler le rend. Tant que le stock n'est pas saisi, rien n'est décompté.
- Les jours restants suivent le rythme (deux prises par jour consomment deux
  fois plus vite). Quand ils atteignent l'alerte, la ligne du rituel le
  signale dans le panneau et dans la notification, et l'événement
  `rituals_stock_low` est émis une fois, pour vos propres automatisations
  (liste de courses, message…).
- Le capteur *Stock* du rituel donne la quantité, avec `days_left` et `low`
  en attributs.

## Notifications

Rituals garde **au plus une notification** par personne sur le téléphone.
Quand quelque chose est dû, la notification liste tout ce qui est dû
maintenant, y compris ce qui tombe dans la **fenêtre de regroupement**
(5 min par défaut) et ce qui est en cours de relance. Chaque nouveau rappel
**remplace** la notification au lieu d'en ajouter une. Cocher un élément,
où que ce soit, la met à jour **sans son**, ou la retire s'il ne reste
rien.

Un élément resté sans réponse après ses propres rappels (et relances) est
listé une fois de plus avec le rappel du rituel suivant, avec son heure
(*depuis 08:00*), puis sort de la notification : les rappels ne
s'accumulent plus toute la journée. Il reste ouvert dans le panneau et la
liste de tâches jusqu'à la fin de la journée, où il compte comme manqué.

### Boutons

Le titre porte l'heure du rappel qui l'a déclenchée. Les lignes suivent
cet ordre : ce qui est dû maintenant, puis les relances *(relance)*, puis
les quotas *(1/3 cette semaine)*. Un élément resté en attente plus tôt
garde sa propre heure *(depuis 12:00)*. Un rituel *N fois par semaine* ou
*N fois par jour* n'apparaît qu'à ses propres rappels, jamais à la
remorque d'un autre rituel. Les repères n'apparaissent jamais.

- Un seul élément : *Fait*, *Reporter*, *Sauter*.
- Plusieurs éléments, tous dus maintenant : *Tout fait*, *Reporter*,
  *Ouvrir*.
- Deux éléments qui ne sont pas tous dus maintenant (un retard ou un
  quota) : un bouton *✓ nom* par élément, et *Ouvrir*.
- Plus d'éléments : *✓ nom* (ou *✓ N*) ne coche que ce qui est dû
  maintenant, *Reporter*, *Ouvrir*. Les retards et les quotas se cochent
  depuis le panneau.

Android affiche au plus trois boutons. Après *Tout fait* ou *Reporter*, la
notification se met à jour sans son et ne revient pas avec les autres
éléments. La durée du report se règle dans les options de la personne
(30 min par défaut). *Ouvrir* mène au **panneau Rituels**, directement sur
le rituel quand la notification n'en montre qu'un (une séance s'ouvre en
mode guidé).

### Horaires calmes et confidentialité

Les rappels qui tombent pendant les **horaires calmes** sont reportés à
leur fin, regroupés dans une seule notification. *Masquer le détail sur
l'écran verrouillé* rend la notification privée sur Android : le contenu
s'affiche une fois le téléphone déverrouillé.

## Séances

### Programme

Un rituel de type *séance* suit un **programme** : un document JSON avec des
blocs (simple, superset, circuit) d'exercices. Chaque exercice a un nombre de
séries, une plage de répétitions et une charge. Importez-le avec
`rituals.import_program` (cible : l'appareil du rituel) ; un nouvel import le
remplace et garde l'historique des exercices toujours présents.

```json
{"name": "Full body A", "rest_seconds": 90, "blocks": [
  {"id": "A", "type": "superset", "exercises": [
    {"id": "squat", "name": "Squat", "sets": 4, "reps": {"min": 8, "max": 15},
     "load": {"type": "weight", "unit": "kg", "step": 2.5, "start": 20}}]}]}
```

| Type de charge | Réglages | Progression |
|---|---|---|
| `weight` | unité (kg ou lb), cran, départ | + cran |
| `level` | liste ordonnée de niveaux, départ | niveau suivant |
| `bodyweight` | aucun | répétitions seulement |
| `time` | cran en secondes, départ | + cran (les répétitions sont des secondes) |

Facultatif : `rest_seconds` sur un bloc ou un exercice (celui de l'exercice
l'emporte, puis celui du bloc, puis celui du programme ; dans un superset ou
un circuit, le repos vient après le dernier exercice du tour), et
`"per_side": true` pour un exercice unilatéral : le mode guidé demande
gauche et droite, et la progression suit le côté le plus faible. Les
répétitions fixes (`"reps": {"min": 12, "max": 12}`) sont acceptées.

### Variantes plus dures

Une charge `level` peut passer à une **variante plus dure** de l'exercice
(pompes sur les genoux, puis pompes). Un niveau est alors un objet avec ses
propres `reps`, `instructions` et `media` ; chacun est facultatif et
remplace celui de l'exercice tant que ce niveau est la charge actuelle. Noms
simples et variantes peuvent se mélanger : les programmes existants restent
valables.

```json
{"id": "pushups", "name": "Push-ups", "sets": 3, "reps": {"min": 8, "max": 15},
 "load": {"type": "level", "levels": [
   "Knee push-ups",
   {"name": "Push-ups", "reps": {"min": 5, "max": 10},
    "instructions": "Body straight, chest to the floor."}]}}
```

La progression suit la plage de répétitions du niveau actuel, et la
proposition indique de repartir du minimum du niveau suivant (ici 5). Le
mode guidé affiche les répétitions, consignes et média du niveau actuel.
Dans l'éditeur, le bouton à côté d'un niveau ouvre ses détails ; laisser un
champ vide reprend celui de l'exercice.

### Notes

Deux textes Markdown facultatifs : `notes` sur le programme (règles
générales, affichées sur l'écran d'introduction de la séance guidée et dans
l'onglet Séances) et `note` sur un bloc (affichée au-dessus du premier
exercice du bloc). L'éditeur a un champ pour chacun.

```json
{"name": "Full body A", "notes": "Expirer sur l'effort.",
 "blocks": [{"id": "A", "type": "superset",
   "note": "Alterner A1 et A2, repos après A2.", "exercises": []}]}
```

### Modifier le programme

Dans le panneau, onglet **Séances**, *Programme* ouvre l'éditeur (*Créer le
programme* pour une séance qui n'en a pas). Il a deux onglets :

- **Éditeur** : le nom du programme et le repos par défaut, puis une carte
  par bloc (identifiant, type *seul* / *superset* / *circuit*, repos
  facultatif après le dernier exercice du tour) avec ses exercices. Replié,
  un exercice se lit `A1 · Squat · 3 × 12–15 · 10 kg` ; dépliez-le pour
  changer ses séries, ses répétitions (*Fixe* aligne max sur min), *par
  côté*, la charge (poids : unité, pas, départ ; niveaux : liste modifiable
  et niveau de départ ; temps : pas en secondes ; poids du corps), la
  progression, le repos, les consignes (*Écrire* / *Aperçu*) et le média.
  Les flèches déplacent blocs et exercices ; un exercice se duplique.
- **JSON** : le programme en texte, à coller, télécharger ou charger depuis
  un fichier. L'éditeur ne se recharge que depuis un JSON valide.

Chaque modification est vérifiée par Home Assistant : une erreur s'affiche
sous son champ et *Enregistrer* reste désactivé tant qu'elle n'est pas
corrigée. Avant d'enregistrer, l'éditeur liste l'effet du changement sur
l'historique :

- exercice supprimé qui a un historique : l'historique est conservé mais ne
  s'affiche plus ;
- nouvel identifiant pour le même exercice : l'historique ne suit pas ;
- charge de départ modifiée alors que l'exercice a déjà une charge courante :
  la charge courante est conservée, sauf si vous cochez *Fixer la charge à…* ;
- niveau courant retiré de la liste.

L'**identifiant** d'un exercice est tiré de son nom à la création. Dès que
l'exercice a un historique, il est verrouillé : l'historique et la charge y
sont rattachés.

### Enregistrer une séance

`rituals.log_session` enregistre les répétitions de chaque série (et la
charge, si elle a changé) et marque la séance faite ; elle est *partielle*
s'il manque des séries. Chaque exercice a un capteur : charge actuelle,
depuis quand, dernière séance et progression proposée ou non.

### Supersets et circuits

La séance guidée suit un **plan** calculé par Home Assistant : un écran
par série, avec un seul compteur (deux pour `per_side`).

- Un **superset** ou un **circuit** se fait **par tours** : A1 série 1, A2
  série 1, repos, A1 série 2, A2 série 2, repos… Un bloc compte autant de
  tours que son exercice qui a le plus de séries ; celui qui en a moins
  sort des derniers tours. Un bloc **single** se fait exercice par
  exercice, toutes les séries à la suite.
- Le **repos** tombe après le dernier exercice de chaque tour (le repos du
  bloc, à défaut celui du programme), aussi avant le bloc suivant ; dans
  un tour, les exercices s'enchaînent (*Enchaînez : A2 …*) sauf si un
  exercice a son propre repos. L'écran de repos démarre tout seul, annonce
  la suite et propose *Passer le repos* et *+15 s* ; le téléphone vibre ou
  sonne à la fin si le navigateur le permet.
- Le compteur est **pré-rempli** avec la même série de la séance
  précédente, sinon la série précédente de cette séance, sinon le bas de
  la plage. Un exercice `time` a un minuteur d'effort.
- *Précédent* garde les valeurs saisies. *Passer cette série* retire une
  série ; *Passer cet exercice* retire ses séries restantes.
- Un **récapitulatif** montre toutes les séries avant *Enregistrer la
  séance* : on y corrige une valeur. L'historique est le même qu'en mode
  exercice par exercice.
- L'écran d'introduction propose le déroulé (*Par tours* ou *Exercice par
  exercice*), mémorisé sur cet appareil. L'écran reste allumé pendant la
  séance ; le fermer demande confirmation avant de perdre les séries, et
  une séance non enregistrée peut être reprise dans l'heure.

### Double progression

Chaque exercice a une plage de répétitions [min, max]. Quand **toutes les
séries** atteignent max pendant `sessions_at_top` séances de suite (2 par
défaut), Rituals **propose** le cran suivant (charge + cran ou niveau
suivant) et de repartir de min. Ce n'est jamais appliqué tout seul :
répondez avec `rituals.accept_progression`. Une proposition refusée revient
après le même nombre de séances. `rituals.set_load` fixe une charge à la
main. L'historique n'est jamais purgé.

## Panneau et carte

### Panneau latéral

L'entrée **Rituels** de la barre latérale est ouverte à tous les
utilisateurs : chacun voit sa propre personne (celle liée à son utilisateur
Home Assistant), et les administrateurs peuvent passer d'une personne à
l'autre. Il a six onglets :

- **Aujourd'hui** : la liste du jour avec *Fait*, *Sauter*, *Reporter* et
  *Annuler*. Touchez un rituel pour son détail : dose, consignes, lien et
  minuteur pour les activités qui ont une durée.
- **Lendemain** : la liste du jour suivant, en lecture seule, pour voir
  ce qui arrive (une séance montre son écran d'introduction).
- **Semaine** : une grille rituel × jour avec l'état de chaque occurrence et
  l'avancement des quotas hebdomadaires ; naviguez dans les semaines passées.
- **Séances** : le mode guidé, une série à la fois (*Fait* sur la ligne
  d'une séance l'ouvre aussi). Ajustez les
  répétitions de chaque série avec − / +, lancez le minuteur de repos,
  passez un exercice, acceptez ou refusez une progression proposée et voyez
  l'évolution de la charge. *Terminer la séance* l'enregistre. *Programme*
  ouvre l'éditeur de programme.
  Une séance s'ouvre sur un **écran d'introduction** : nom du programme,
  notes, consignes du rituel, résumé (blocs · exercices · ~minutes) et
  *Commencer* ; ⓘ réaffiche les notes pendant la séance, et la note d'un
  bloc apparaît au-dessus de son premier exercice. Chaque carte de séance
  montre les notes du programme (repliées si longues) et un tableau des
  charges actuelles avec les séances au max (↑ : une progression attend).
- **Statistiques** : la régularité semaine par semaine (globale, puis une
  ligne par rituel) et la courbe de charge de chaque exercice, sur 4 à
  52 semaines.
  Tous les rituels suivis sont listés, même sans rien de prévu encore ;
  les périodes avant la création d'un rituel sont hachurées (*pas encore
  créé*) et ne comptent pas. *30 derniers jours* montre une barre par
  jour, le taux du capteur du jour en fin de journée.
- **Historique** : les derniers jours (7 à 365) et l'export JSON.

Tout se met à jour en direct quand un rituel est coché ailleurs
(notification, liste de tâches, automatisation).

### Carte de tableau de bord

La carte affiche les rituels du jour avec leurs boutons, et un raccourci vers
le panneau. Aucune ressource à ajouter : cherchez *Rituals* dans le
sélecteur de cartes, ou utilisez le YAML :

```yaml
type: custom:rituals-card
title: Rituals          # optional
entry_id: 0123abcd...   # optional: the viewer's own person by default
hide_closed: false      # optional
```

## Entités

| Entité | Contenu |
|---|---|
| `todo.rituals_<personne>` | liste du jour : cocher un élément le marque fait |
| `calendar.rituals_<personne>` | occurrences passées et à venir |
| `sensor.rituals_<personne>_today` | taux de réalisation du jour, avec les listes à faire et faites |
| `sensor.rituals_<personne>_week` | taux de réalisation de la semaine, avec les quotas hebdomadaires et un bilan par rituel et par séance |
| `sensor.rituals_<personne>_last_week` | la même chose pour la semaine précédente, figée : pratique pour un bilan le lundi |
| par rituel | prochaine échéance, série, interrupteur *Actif* pour le mettre en pause |
| par prise avec stock | stock restant, jours restants, stock bas |
| par exercice | charge actuelle, depuis quand, progression proposée |

## Services

| Service | Effet |
|---|---|
| `rituals.complete` | marque comme fait |
| `rituals.skip` | saute |
| `rituals.snooze` | reporte le rappel (minutes) |
| `rituals.import_program` | importe un programme de séance |
| `rituals.log_session` | enregistre une séance |
| `rituals.accept_progression` | accepte ou refuse un cran proposé |
| `rituals.set_load` | fixe une charge à la main |
| `rituals.restock` | ajoute au stock d'une prise ou le fixe |
| `rituals.export` | exporte l'historique (JSON ou CSV) |

Chaque service cible une occurrence (`occurrence_id`, l'uid de l'élément de
liste), un rituel (son appareil : l'occurrence en cours) ou une personne
(tout ce qui est dû maintenant).

## Assist et agents IA

Rituals ajoute cinq intents à Home Assistant :

| Intent | Effet |
|---|---|
| `RitualsComplete` | marque un rituel comme fait, par son nom |
| `RitualsSkip` | le saute |
| `RitualsSnooze` | reporte son rappel (minutes) |
| `RitualsRestock` | ajoute une quantité au stock d'une prise |
| `RitualsStatus` | ce qui reste aujourd'hui ou ce qui est prévu demain, l'avancement du jour et le taux de la semaine ; avec un nom, l'état, la série, le prochain horaire et le stock de ce rituel |

**Les agents IA** (agents de conversation OpenAI, Anthropic, Ollama… avec
l'API *Assist*, et le serveur MCP) les reçoivent comme outils dès que la
liste de tâches Rituals d'une personne est exposée dans *Paramètres →
Assistants vocaux → Exposer*. Rien d'autre à régler : « j'ai pris ma
vitamine D », « qu'est-ce qu'il me reste ? ».

**L'agent Assist intégré** ne comprend que ses propres phrases : copiez le
fichier d'exemple de votre langue, `custom_sentences/<lang>/rituals.yaml`
dans le dossier `docs` du dépôt, vers `<config>/custom_sentences/<lang>/`
puis redémarrez Home Assistant. Adaptez les phrases à votre goût.

Qui et quoi est accessible :

- les rituels d'une personne seulement si sa liste de tâches est exposée à
  l'assistant ;
- sans personne dans la demande, la personne liée à l'utilisateur qui parle
  passe en premier ;
- un rituel seulement si son option *Assistants vocaux et agents IA* est
  activée (par défaut). Désactivez-la pour un rituel que vous préférez
  garder loin d'un agent dans le cloud, un médicament par exemple. L'option
  ne couvre que les intents Rituals : la liste de tâches et le calendrier
  suivent leur propre exposition ;
- un simple rappel (non suivi) peut être reporté mais pas validé ; un repère
  n'est jamais accessible.

Le nom est reconnu sans tenir compte des majuscules ni des accents, et une
partie suffit quand un seul rituel correspond.

## Questions

**Est-ce le diffuseur de parfum Rituals ?** Non. C'est l'intégration
*Rituals Perfume Genie* (`rituals_perfume_genie`) ; les deux peuvent être
installées côte à côte.

**Que devient mon historique ?** Les occurrences sont conservées un an par
défaut (*Conservation de l'historique des occurrences* dans les options) ;
les séances seront toujours conservées.

**Assist peut-il répondre aux questions sur ma journée ?** Oui : exposez
`calendar.rituals_<personne>` à Assist. Chaque événement porte la dose, les
consignes et le lien du rituel (et un résumé pour une séance avec programme),
puis son état (« À faire », « Fait à 08:12 »…) ; les repères ne portent que
leurs consignes. Un rituel *N fois par semaine* apparaît comme un événement
par jour à son heure de rappel : les jours où il a été fait, puis aujourd'hui
et les jours restants tant que l'objectif n'est pas atteint.

**Le panneau ou la carte reste vide après une mise à jour.** Chaque version
sert ses fichiers à une nouvelle adresse, et une page restée ouverte pendant
une mise à jour affiche *Rituals a été mis à jour* avec un bouton
*Recharger*. Une ressource de tableau de bord ajoutée à la main sous
`/rituals_static/` ne fonctionne plus (l'adresse a été retirée en 0.12.0) :
une réparation dans *Paramètres → Système → Réparations* le signale ;
supprimez la ressource, la carte est chargée automatiquement.

**Aucun rappel n'arrive sur le téléphone.** Si le service de notification
choisi pour une personne n'existe plus (application compagnon supprimée,
téléphone renommé), une réparation le signale : choisissez le service
`notify.mobile_app_…` actuel dans les options de la personne.

**Que joindre à un rapport de bug ?** Les diagnostics de la personne
(*Paramètres → Appareils et services → Rituals → ⋮ → Télécharger les
diagnostics*). Les noms, doses, consignes et liens sont masqués.
