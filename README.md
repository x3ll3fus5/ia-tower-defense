# ia-tower-defense

Ce dépôt contient une IA simple pour analyser des parties de tower defense, choisir des emplacements de tours, et apprendre de ses résultats.

## Contenu

- `tower_defense_ai/env.py` : simulation d'une vague de tower defense avec des ennemis et des tours.
- `tower_defense_ai/ai.py` : agent d'IA qui analyse les ennemis, choisit des tours et ajuste ses poids après chaque simulation.
- `tower_defense_ai/search.py` : interface de recherche internet simple (simulation/placeholder).
- `run.py` : exemple d'exécution qui lance plusieurs épisodes d'apprentissage.

## Utilisation

1. Installez Python 3.11+.
2. Lancez l'IA :

```bash
python run.py
```

3. Pose des questions en français dans la console :

- `Que dois-je placer ?`
- `Quel est mon budget ?`
- `Parle-moi de la vague`
- `quitter`

## Fonctionnalités

- Mode conversationnel pour demander des conseils
- Analyse des vagues d'ennemis
- Recommandation de tours et positionnement
- Apprentissage simple entre les simulations
- Interface de recherche internet pour enrichir les stratégies

## Prochaines améliorations possibles

- Ajouter une vraie boucle de jeu plus détaillée
- Utiliser un algorithme de renforcement plus sophistiqué
- Connecter l'agent à une API de recherche réelle
