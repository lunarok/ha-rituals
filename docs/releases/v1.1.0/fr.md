Rituals **1.1.0** : Assist et les agents IA peuvent désormais valider, sauter, reporter et consulter vos rituels par leur nom.

### Nouveautés
1. **À la voix et par chat.** Cinq intents : marquer un rituel comme fait, le sauter, le reporter, réapprovisionner une prise, et demander ce qui reste aujourd'hui, ce qui est prévu demain ou où en est un rituel (état, série, prochain horaire, stock). Les réponses sont en français, anglais, allemand, espagnol et indonésien.
2. **Les agents IA** (agents de conversation avec l'API Assist, serveur MCP) les reçoivent comme outils dès que la liste de tâches Rituals d'une personne est exposée dans *Assistants vocaux*. Sans personne dans la demande, la personne de l'utilisateur qui parle passe en premier.
3. **Agent Assist intégré** : des phrases d'exemple prêtes à l'emploi dans `docs/custom_sentences/<lang>/rituals.yaml`, à copier dans `<config>/custom_sentences/<lang>/`.
4. **Nouvelle option de rituel *Assistants vocaux et agents IA*** (activée par défaut) : désactivez-la pour garder un rituel, un médicament par exemple, hors de portée des intents.

### Changements
- Guide utilisateur : nouvelle section « Assist et agents IA ».
- Rien ne change pour les rituels existants : ils restent tous accessibles tant que vous ne désactivez pas l'option.

### Prérequis
- Home Assistant **2026.3** ou plus récent.
