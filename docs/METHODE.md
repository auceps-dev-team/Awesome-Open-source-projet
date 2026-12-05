# Méthode et limites

## Pipeline

```
opensourceprojects.dev ─┐                    ┌─ git (sans jeton) : dernier commit, fichiers racine, texte LICENSE
                        ├─ scrape → raw/*.jsonl ─ build ─ enrich ─┤
bestgithubrepositories ─┘                    └─ GitHub GraphQL (GITHUB_TOKEN) : étoiles, topics, archivé, langage, SPDX
                                                        │
                                   build → projects.jsonl + index.sqlite (FTS5) → find / brief / readme / eval
```

| Étape | Commande | Détail |
|---|---|---|
| Collecte | `python -m aosp scrape` | Incrémentale : s'arrête après 2 pages sans dépôt nouveau. `--full` pour tout reparcourir (≈ 330 pages, ≈ 6 min avec 1 s entre requêtes). Échoue si la page 1 ne donne aucune fiche (site modifié). |
| Fusion | `python -m aosp build` | Clé = `owner/repo` en minuscules. Description la plus longue, étoiles max, dates de sélection min/max, liens vers les pages sources. |
| Enrichissement | `python -m aosp enrich` | GraphQL si `GITHUB_TOKEN` est défini, sinon git. Ne revérifie que les dépôts vus il y a plus de 30 jours (`--stale-days`). |
| Index | automatique | SQLite FTS5, tokeniseur `porter unicode61 remove_diacritics 2`, poids par colonne (nom ×4, description ×2, topics ×2…). |
| Catalogue | `python -m aosp readme` | README (8 meilleurs par sous-domaine) et `liste/*.md` (tout, par domaine, et par besoin). |
| Contrôle | `python -m aosp eval` | Taux de réussite à k sur `eval/golden.json` + références adoptées du journal. |

## Classement d'une recherche

1. **Compréhension** de la requête française : besoins reconnus (`data/besoins.json`, mots `fr`), termes directs traduits par le lexique, technologies citées (`Laravel`, `Flutter`…).
2. **Candidats** : correspondances plein texte sur les termes directs, puis sur les termes d'expansion du besoin, plus tous les projets étiquetés avec le besoin.
3. **Score** sur 100 :

| Composante | Poids | Calcul |
|---|---|---|
| Pertinence | 45 % | 50 % termes directs + 20 % expansion + 30 % besoins couverts (sans besoin reconnu : 80/20). Divisée par deux pour les listes de liens et les cours en usage `noyau` ou `pile`. |
| Licence | 15 % | Adéquation de la classe de licence à l'usage (tableau `FIT` de `aosp/licenses.py`). |
| Activité | 15 % | Dernier commit : ≤ 3 mois 1,0 ; ≤ 1 an 0,8 ; ≤ 2 ans 0,5 ; au-delà 0,2 ; archivé 0. |
| Popularité | 10 % | log10(étoiles + 1) / 5, plafonné à 1 ; inconnue 0,3. |
| Pile technique | 10 % | Techno demandée : 1 ou 0,15. Sinon profil d'équipe : framework préféré 1 ; famille préférée 0,85 ; acceptable 0,55 ; autre 0,25 ; ×0,4 si hébergement lourd et budget faible. Sans profil : 0,5. |
| Consensus | 5 % | Présent sur les deux sites : 1, sinon 0,5. |

**Exclusions par défaut** : dépôts disparus ou archivés ; en usage `noyau` et `pile`, licences non libres (Elastic, BUSL, SSPL, Sustainable Use, FSL, PolyForm, Commons Clause, CC BY-NC) et dépôts sans licence. `--tout` les réintègre.

## Licences

Détection par le texte du fichier LICENSE : on retient la licence dont le titre apparaît **le plus tôt** (la GPL-3 cite l'AGPL plus bas, la GPL-2 cite la « Library GPL »). Identifiant SPDX en repli. L'API GitHub prime quand elle donne un identifiant précis. Les dossiers `ee/`, `enterprise/`, `commercial/` sont signalés (open core).

| Classe | Exemples | Noyau (fork commercial) |
|---|---|---|
| permissive | MIT, Apache-2.0, BSD, ISC | Oui, garder la notice |
| copyleft-faible | LGPL, MPL-2.0, EPL-2.0 | Oui, modifications de la bibliothèque à partager |
| copyleft | GPL-2.0, GPL-3.0 | Oui en SaaS ; sources à fournir si on distribue |
| copyleft-reseau | AGPL-3.0, OSL-3.0, EUPL-1.2 | Oui, mais publier le code modifié aux utilisateurs du SaaS |
| non-libre | Elastic-2.0, BUSL-1.1, SSPL, Sustainable Use, FSL, PolyForm NC | Non sans accord de l'éditeur |
| aucune | pas de fichier LICENSE | Non : tous droits réservés |
| inconnue | licence maison | Lire le fichier |

## État au 5 décembre 2026

- 4 207 dépôts (2 320 vus seulement sur opensourceprojects.dev, 1 416 seulement sur bestgithubrepositories.com, 471 sur les deux), après fusion des dépôts renommés sur GitHub.
- 4 207 vérifiés (git et API GitHub : licence, dernier commit, fichiers racine, étoiles, topics) ; 34 introuvables (supprimés ou devenus privés) ; 55 archivés.
- Étoiles connues pour 4 179 dépôts, dont 4 173 lues par l'API GitHub.
- Requêtes de contrôle : 15 sur 17 réussies (0,882), MRR 0,636. Le contrôle suit les dépôts renommés.

## Limites connues

- **Le catalogue penche vers l'IA et les outils de développeurs** (≈ 30 % IA & agents). Les logiciels métier sont rares : 14 projets pour « caisse et stock », 23 pour « rendez-vous », aucun outil de collecte de terrain (ODK, KoBoToolbox). Un score faible sur un besoin métier signifie souvent « pas dans le catalogue », pas « n'existe pas ».
- **Les descriptions sont courtes** : un dépôt mal décrit (ex. `4jean/lav_sms`, gestion scolaire, décrit sans « management ») sort mal classé. Les topics GitHub, ajoutés par l'enrichissement GraphQL, corrigent en partie : ils sont lus comme des étiquettes (un topic compte si un motif le prend dès son début, hors des étiquettes trop générales de `topics_exclus`) et ne décident du domaine que si la description ne suffit pas.
- **Les requêtes de contrôle** ont été écrites à partir de la feuille de route 2027, elle-même tirée de ce catalogue : elles mesurent la cohérence, pas la capacité à découvrir. Le journal des références ajoutera des cas indépendants.
- **La taxonomie est par mots-clés** : un projet peut tomber dans un domaine voisin. Les sens connus d'un mot ambigu sont écartés au cas par cas (« long-form » ou « survey of… » ne font pas un outil de formulaires), mais d'autres restent : un formulaire PDF à remplir ou l'OCR de formulaires papier comptent encore comme « formulaires ». Les besoins (multi-étiquettes) sont plus fiables que le domaine (unique) pour chercher.
- **La licence est triée automatiquement** : ce n'est pas un avis juridique.
