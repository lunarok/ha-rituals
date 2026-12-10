Premier aperçu de **Rituals**, un suivi des rituels et habitudes de bien-être pour Home Assistant. Cette bêta pose les fondations : les rappels par notification, les séances et le panneau latéral arrivent dans les versions suivantes.

### Personnes et rituels
Ajoutez une entrée par personne (`person.*`), puis un **rituel** par sous-entrée : un type (*prise*, *séance*, *activité*), un rythme (tous les jours à heures fixes, certains jours de la semaine, N fois par jour sans horaire fixe, N fois par semaine aux jours au choix), un profil de relance (aucun, simple, insistant, nuit) et le **suivi** de la réalisation (désactivé : simple rappel, rien à cocher).

### Entités
- `todo.rituals_<personne>` : la liste du jour, cocher un élément le marque fait (depuis Assist, les tuiles et l'app).
- `calendar.rituals_<personne>` : occurrences passées et à venir.
- `sensor.rituals_<personne>_today` et `_week` : taux de réalisation ; quotas hebdomadaires dans les attributs.
- Par rituel : prochaine échéance, série, et un interrupteur *Actif* pour le mettre en pause.

### Services
`rituals.complete`, `rituals.skip`, `rituals.snooze` : par occurrence, par rituel, ou pour une personne (tout ce qui est dû maintenant).

### Pas le diffuseur de parfum
Cette intégration (`rituals`) n'a rien à voir avec *Rituals Perfume Genie* (`rituals_perfume_genie`) ; les deux peuvent être installées côte à côte.

### Prérequis
- Home Assistant **2026.3** ou plus récent (icône livrée avec l'intégration).
- Interface en anglais et en français.
