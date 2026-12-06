# CLAUDE.md : Awesome Open Source Projet

Ce dépôt est le point de départ de **tout nouveau projet** d'Auceps Digital. Son rôle : ne jamais commencer de zéro, toujours partir de la meilleure référence open source connue.

## Règle 1 : les 4 questions de direction (absolues, toujours présentes)

Avant toute tâche non triviale, ici ou dans un autre dépôt qui importe ce fichier, écris en tête de ta réponse une section courte :

1. **Que ferait un expert dans le domaine pour résoudre ce problème ?**
2. **De quelle matière brute je pars ?** (fichiers, dépôts, données, contraintes nommés précisément)
3. **Quelles méthodes autres que celles demandées vais-je appliquer ?** (au moins deux)
4. **Quelle sera la preuve, que ni moi ni l'utilisateur ne pourrons fournir aujourd'hui, que la tâche est accomplie ?** Et comment la mesurer plus tard.

Puis applique ces réponses dans le travail. Avant de déclarer la tâche terminée, reviens à la question 4 : dis ce qui est prouvé, ce qui ne l'est pas, et ce qui a été mis en place pour le mesurer. Détails et exemples : [docs/QUESTIONS.md](docs/QUESTIONS.md).

## Règle 2 : jamais de projet à partir de zéro

Quand l'utilisateur demande un nouveau produit, module ou fonctionnalité d'ampleur :

1. Lance le skill `find-reference` (ou la commande `/reference <besoin>`). Il commence par **qualifier le besoin** : lectures possibles de la demande, questions décisives à l'utilisateur (au plus 2 si la demande est claire, 4 si elle est vague), questions métier cachées (droit, paiement, données). À défaut du skill :
   ```bash
   python -m aosp brief "<besoin en français>" --profil auceps          # fiche de départ en 4 questions
   python -m aosp find "<besoin>" --usage noyau|pile|reference --json   # résultats bruts
   ```
2. Cherche **aussi hors du catalogue** (recherche GitHub par topics et par description, modules des grands écosystèmes) : le catalogue ne contient pas tout.
3. **Le score ordonne, il ne prouve pas.** Un dépôt hors sujet peut dépasser 80/100 quand le catalogue n'a rien sur le sujet. Classe chaque candidat (répond, voisin, hors sujet) en lisant sa description, son README et son modèle de données.
4. Présente les 3 meilleurs candidats qui répondent, avec licence, activité, pile technique et alertes, et recommande-en un. Dis pourquoi les autres sont écartés. Si aucun ne répond, dis-le, avec le périmètre cherché, avant d'envisager un départ de zéro. N'appelle un candidat « éprouvé » ou « solide » que s'il a des tests ou une intégration continue, au moins deux auteurs humains actifs sur 12 mois (robots et comptes de service écartés), un code d'au moins un an sans réécriture complète, et des issues fermées ces 6 derniers mois. La fonction dont dépend le besoin doit elle aussi avoir un an et des tests. Sinon écris « à consolider » et ce qui manque.
5. **Vérifie la licence du commit exact** avant tout fork commercial : fichier LICENSE du commit et son historique (une licence peut avoir changé), dossiers `ee/` ou `enterprise/`, marque déposée, clauses d'attribution. La classe de licence du catalogue est un tri automatique, pas un avis juridique.
6. Consigne la décision : `python -m aosp journal add --projet ... --requete ... --choisi owner/repo --usage ... --raison ...`. À la livraison ou à l'abandon : `python -m aosp journal close <id> --issue adopte|abandonne|remplace --jours-mvp N --note ...`. Le journal est privé (`~/.aosp/references.jsonl` ou `AOSP_JOURNAL`), hors de ce dépôt.
7. **Ce dépôt est public.** N'y recopie jamais le projet de l'utilisateur (nom, client, description, requête exacte, mention d'un « vrai projet ») : ni fichier, ni message de commit, ni issue. Une amélioration du catalogue tirée d'un projet réel se décrit comme un besoin générique.

Usages : `noyau` = forker et vendre (licences non libres et dépôts sans licence exclus) ; `pile` = dépendance ; `reference` = s'inspirer sans copier de code.

## Travailler sur ce dépôt

- Python 3.10+, **bibliothèque standard uniquement**. N'ajoute pas de dépendance.
- Pipeline : `scrape` → `build` → `enrich` → `build` → `readme` → `eval`. Sources : `aosp/sources/` (deux sites, une liste awesome, topics GitHub par besoin). `data/index.sqlite` est régénéré, jamais versionné.
- Données : `data/raw/*.jsonl` (fiches brutes, ajout seulement), `data/enrichment.jsonl` (licence, commit, étoiles), `data/projects.jsonl` (catalogue fusionné, généré). Ne modifie pas `projects.jsonl` à la main : corrige la source, la taxonomie (`aosp/taxonomy.py`, `data/besoins.json`) ou la détection de licence (`aosp/licenses.py`).
- Toute modification du classement passe par `python -m aosp eval` (seuil dans `eval/golden.json`) et `python -m unittest discover -s tests`. N'ajuste pas `eval/golden.json` pour faire passer un changement : ajoute des cas, n'en retire pas.
- Si un site change de structure : enregistre la nouvelle page dans `tests/fixtures/`, adapte `aosp/sources/<site>.py`, puis relance les tests.
- Respecte les `robots.txt` des sites et le délai entre requêtes (`aosp/fetch.py`). Ne collecte pas les pages interdites.
- Couverture : `data/couverture.json` compare, à chaque collecte, les fiches listées dans le sitemap de chaque site aux fiches lues. Un écart durable signale un collecteur à réparer.

## Utiliser ce dépôt depuis un autre projet

Dans le `CLAUDE.md` global (`~/.claude/CLAUDE.md`) ou celui d'un projet, ajoute une ligne d'import vers ce fichier :

```
@C:/Users/<vous>/source/Awesome-Open-source-projet/CLAUDE.md
```

et copie le skill dans `~/.claude/skills/find-reference/` (voir [docs/INSTALLATION.md](docs/INSTALLATION.md)). Définis la variable d'environnement `AOSP_HOME` vers le dossier du dépôt.
