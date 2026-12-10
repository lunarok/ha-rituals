Rituals **0.13.0** : **le stock des prises**. Rien ne change pour une prise tant que vous n'activez pas son stock.

### Nouveautés
1. **Stock d'une prise.** Dans les détails du rituel : *Stock utilisé par prise* (1 gélule, 2 gouttes, 0,5…), une unité facultative et l'*Alerte de stock* (7 jours par défaut). Laissez *Stock utilisé par prise* vide pour ne pas suivre le stock.
2. **Réapprovisionnement** depuis le panneau (fiche du rituel, *Stock* : *Ajouter* une boîte ou *Fixer à* après comptage) ou avec la nouvelle action `rituals.restock`.
3. **Décompte automatique.** Chaque prise marquée faite consomme le stock, l'annuler le rend (aussi pour *N fois par jour*).
4. **Jours restants selon le rythme prévu**, et une **alerte de stock bas** :
   - sur la ligne du rituel, dans le panneau et dans la notification ;
   - avec l'événement `rituals_stock_low`, émis une fois, pour vos propres automatisations.
5. **Capteur *Stock*** par rituel : la quantité, avec `days_left`, `low` et `since` en attributs.

### Changements
- L'export JSON et les diagnostics incluent le stock.
- Guide : nouvelle section *Stock des prises*.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
