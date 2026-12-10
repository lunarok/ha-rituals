Rituals **0.12.0**, première version stable : **consignes en Markdown, éditeur visuel de programme, et de l'aide quand quelque chose ne va pas**. Changements depuis la 0.1.0-beta.7.

### Nouveautés
1. **Consignes en Markdown.** Les consignes d'un rituel et d'un exercice s'affichent mises en forme dans le panneau, la carte et la séance guidée : gras, italique, listes, liens, titres et citations. Le calendrier (et Assist) reçoit un texte simple et propre : `**Squat**` devient `Squat`, un lien devient `texte (url)`. Le champ *Consigne* du formulaire le rappelle.
2. **Éditeur visuel de programme.** Dans l'onglet **Séances**, *Programme* ouvre un éditeur : blocs (type, repos), exercices (séries, répétitions, par côté, charge et niveaux, progression, repos, consignes avec aperçu, média), déplacés par flèches, dupliqués ou supprimés. Le JSON reste disponible dans un second onglet (coller, télécharger, charger un fichier). Chaque modification est vérifiée par Home Assistant : les erreurs s'affichent sous leur champ et bloquent *Enregistrer* ; avant l'enregistrement, l'éditeur indique l'effet sur l'historique (exercice supprimé, nouvel identifiant, charge de départ modifiée alors qu'une charge courante existe, niveau courant retiré) et peut fixer la nouvelle charge. Une séance sans programme propose *Créer le programme*.
3. **Bandeau de mise à jour.** Un panneau ou une carte resté ouvert pendant une mise à jour affiche *Rituals a été mis à jour* avec *Recharger*.
4. **Diagnostics** (noms, doses, consignes et liens masqués) et **réparations** : service de notification introuvable pour une personne, ressource de tableau de bord obsolète.

### Changements
- L'adresse sans version `/rituals_static/` est retirée (obsolète depuis la 0.1.0-beta.6). Si une ressource de tableau de bord y pointe encore, une réparation demande de la supprimer : la carte est chargée automatiquement.
- README : captures d'écran. Guide : *Consignes en Markdown*, *Modifier le programme* et les nouvelles questions.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
