# Contribuer

Toute contribution commence par les [4 questions de direction](docs/QUESTIONS.md), rappelées dans le modèle de pull request.

## Ajouter ou corriger un besoin

`data/besoins.json` : `fr` = mots du client, `en` = motifs cherchés dans les dépôts, `lexique` = traductions directes. Après modification : `python -m aosp build && python -m aosp eval`.

## Ajouter une requête de contrôle

Ajoutez un cas dans `eval/golden.json` **avant** de toucher au classement, avec la référence que vous attendez et le rang acceptable (`k`). Ne retirez jamais un cas pour faire passer un changement.

## Un site a changé

1. Enregistrez la nouvelle page dans `tests/fixtures/`.
2. Adaptez `aosp/sources/<site>.py` jusqu'à ce que `python -m unittest discover -s tests` passe.
3. Lancez `python -m aosp scrape --max-pages 2` pour vérifier en conditions réelles.

## Proposer un dépôt absent des sources

Ce catalogue reflète trois sélections publiques (deux sites et une liste awesome), complétées par des topics GitHub choisis besoin par besoin (`topics_github` dans `data/besoins.json`). Pour un dépôt hors sélection, ajoutez une ligne dans `data/raw/manuel.jsonl` (même format que les autres fichiers bruts, `"source": "manuel"`) puis `python -m aosp build`.

## Style

Python 3.10+, bibliothèque standard uniquement, messages et documentation en français.
