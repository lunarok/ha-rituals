Rituals **0.16.0** : **notes de programme, onglet Lendemain et statistiques complétées**. Rien à faire de votre côté : les programmes existants restent valables.

### Nouveautés
1. **Notes de programme et de bloc.** Un programme peut porter des `notes` et un bloc une `note` (Markdown, facultatif). La séance guidée s'ouvre maintenant sur un écran d'introduction : nom du programme, notes, consignes du rituel, résumé (blocs · exercices · ~minutes) et *Commencer*. Le bouton ⓘ réaffiche les notes pendant la séance, et la note d'un bloc apparaît au-dessus de son premier exercice. L'éditeur visuel a un champ pour chacune, avec aperçu.
2. **Onglet Lendemain.** Entre Aujourd'hui et Semaine, la liste du jour suivant, en lecture seule.
3. **Onglet Séances.** Chaque séance montre les notes du programme (repliées si longues) et un tableau des charges actuelles avec les séances au max, plus un lien vers les courbes.
4. **Statistiques.** Tous les rituels suivis sont listés, même sans rien de prévu encore. Les périodes avant la création d'un rituel sont hachurées et ne comptent plus. Nouvelle vue *30 derniers jours* : une barre par jour, le taux du capteur du jour en fin de journée.

### Changements
- Éditeur : *Fixe* est cochée quand le min et le max d'un exercice sont égaux ; la décocher garde la valeur, et le JSON reste identique si rien n'est modifié.
- WebSocket : `rituals/stats` accepte `granularity` (`week` ou `day`) et `days` ; `rituals/today` accepte `offset` (1 = demain) ; `rituals/session` donne `instructions` et `minutes`.
- Guide utilisateur et README mis à jour.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
