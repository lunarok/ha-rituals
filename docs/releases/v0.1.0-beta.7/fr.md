Rituals bêta 7 : **une notification groupée qui dit quand, et ne valide que ce qui est dû**. Rien à faire de votre côté.

### Corrections
1. **Le titre porte l'heure du rappel qui l'a déclenchée**, et non celle de l'élément le plus ancien. Les lignes sont ordonnées : dû maintenant, puis relances *(relance)*, puis quotas *(1/3 cette semaine)*. Un élément resté en attente plus tôt garde sa propre heure sur sa ligne *(depuis 12:00)*.
2. **Un quota ne s'invite plus.** Un rituel *N fois par semaine* ou *N fois par jour* n'est ajouté à la notification qu'à ses propres rappels (heure indicative, relances, escalade de fin de semaine), et non à chaque rappel d'un autre rituel.
3. **Tout fait ne valide que ce qui est dû maintenant** (le rappel en cours et ses relances). Le libellé n'est *Tout fait* que si tous les éléments listés seront cochés ; sinon les boutons nomment ce qu'ils cochent.
4. Après *Tout fait* ou *Reporter*, la mise à jour est silencieuse et ne revient pas avec les éléments qui n'étaient pas dus. Les repères n'apparaissent jamais dans la notification.

### Changements
- Boutons (Android en affiche au plus trois) :
  - un élément : *Fait*, *Reporter*, *Sauter* ;
  - plusieurs éléments tous dus maintenant : *Tout fait*, *Reporter*, *Ouvrir* ;
  - deux éléments pas tous dus maintenant : *✓ nom* pour chacun, et *Ouvrir* ;
  - plus d'éléments : *✓ nom* (ou *✓ N*) pour ce qui est dû maintenant, *Reporter*, *Ouvrir*.
- Guide : *Notifications › Boutons* décrit le titre, l'ordre des lignes et les boutons.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
