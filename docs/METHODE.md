# Méthode et limites

## Pipeline

```
opensourceprojects.dev ───────┐ pages + sitemap
bestgithubrepositories.com ───┤ pages + sitemap                      ┌─ git (sans jeton) : dernier commit, fichiers racine, texte LICENSE
awesome-digital-escape-tools ─┤ README          ─ scrape → raw/*.jsonl ─ build ─ enrich ─┤
topics GitHub par besoin ─────┘ API de recherche                     └─ GitHub GraphQL (GITHUB_TOKEN) : étoiles, topics, archivé, langage, SPDX
                                                        │
                                   build → projects.jsonl + index.sqlite (FTS5) → find / brief / readme / eval
```

| Étape | Commande | Détail |
|---|---|---|
| Collecte | `python -m aosp scrape` | Pages des sites, incrémentale : s'arrête après 2 pages sans dépôt nouveau (`--full` pour tout reparcourir). Puis **complément par le sitemap** : chaque fiche listée et encore inconnue est lue sur sa propre page, et `data/couverture.json` note fiches du sitemap / fiches lues. Échoue si la page 1 ne donne aucune fiche, si le sitemap est vide, ou si plusieurs pages de fiches n'ont plus la structure attendue (site modifié). Ensuite la liste awesome (une page) et les topics GitHub (jeton requis, sinon sautés ; au moins 500 étoiles, le 5e centile des dépôts retenus par les sélections, pour remplacer le tri éditorial que cette source n'a pas ; un topic qui ne répond pas est retenté une fois puis sauté, la source échoue si plus de la moitié manquent). |
| Fusion | `python -m aosp build` | Clé = `owner/repo` en minuscules. Description la plus longue, étoiles max, dates de sélection min/max, liens vers les pages sources. |
| Enrichissement | `python -m aosp enrich` | GraphQL si `GITHUB_TOKEN` est défini, sinon git. Ne revérifie que les dépôts vus il y a plus de 30 jours (`--stale-days`). |
| Index | automatique | SQLite FTS5, tokeniseur `porter unicode61 remove_diacritics 2`, poids par colonne (nom ×4, description ×2, topics ×2…). |
| Catalogue | `python -m aosp readme` | README (8 meilleurs par sous-domaine) et `liste/*.md` (tout, par domaine, et par besoin). |
| Contrôle | `python -m aosp eval` | Taux de réussite à k sur `eval/golden.json` + références adoptées du journal. |

## Classement d'une recherche

1. **Compréhension** de la requête française : besoins reconnus (`data/besoins.json`, mots `fr`), termes directs traduits par le lexique, technologies citées (`Laravel`, `Flutter`…). Un mot ambigu laissé seul (`ambigus` : « agents », « tickets ») ne déclenche aucun besoin, pas même par les motifs anglais ; seules ses formes précises comptent (« agents IA », « tickets de caisse », « système de tickets »). Mesuré le 6 décembre 2026 : « agents collecteurs » déclenchait le besoin IA, et « tickets de caisse » le support client.
2. **Candidats** : correspondances plein texte sur les termes directs, puis sur les termes d'expansion du besoin, plus tous les projets étiquetés avec le besoin.
3. **Score** sur 100 :

| Composante | Poids | Calcul |
|---|---|---|
| Pertinence | 45 % | 50 % termes directs + 20 % expansion + 30 % besoins couverts (sans besoin reconnu : 80/20). Divisée par deux pour les listes de liens et les cours en usage `noyau` ou `pile`. |
| Licence | 15 % | Adéquation de la classe de licence à l'usage (tableau `FIT` de `aosp/licenses.py`). |
| Activité | 15 % | Dernier commit : ≤ 3 mois 1,0 ; ≤ 1 an 0,8 ; ≤ 2 ans 0,5 ; au-delà 0,2 ; archivé 0. |
| Popularité | 10 % | log10(étoiles + 1) / 5, plafonné à 1 ; inconnue 0,3. |
| Pile technique | 10 % | Techno demandée : 1 ou 0,15. Sinon profil d'équipe : framework préféré 1 ; famille préférée 0,85 ; acceptable 0,55 ; autre 0,25 ; ×0,4 si hébergement lourd et budget faible. Sans profil : 0,5. |
| Consensus | 5 % | Retenu par au moins deux sélections éditoriales (les deux sites, la liste awesome) : 1, sinon 0,5. La source par topics, mécanique, ne compte pas. |

**Multiplicateurs** appliqués au score total : × 0,8 quand une technologie est demandée (dans la requête, comme « android », ou par `--tech`) et que le dépôt ne l'utilise pas ; × 0,85 en usage `noyau` pour une licence restée « inconnue ».

**Le score ordonne, il ne prouve pas la pertinence.** La part « termes directs » est relative au meilleur candidat de la liste, et 55 % du score ne dépend pas de la requête : quand le catalogue n'a rien sur un sujet, le moins mauvais candidat peut dépasser 80/100 (mesuré le 5 décembre 2026 : un CRM à 84,5 pour une demande que rien dans le catalogue ne couvre). Les besoins attachés aux projets viennent aussi de mots-clés (un outil de build nommé « farm » est étiqueté agriculture). Le tri entre vrais et faux candidats revient donc à la lecture des dépôts : c'est la phase 3 du skill `find-reference`.

**Pertinence minimale quand une technologie est demandée** : le candidat doit couvrir un besoin métier de la requête, ou contenir ses mots (score direct relatif ≥ 0,5). Un besoin déclenché seulement par un nom de plateforme (« android » → mobile) ne compte pas comme besoin métier : sans cette règle, une recherche « budget android » remontait des jeux et des outils de test Android.

**Exclusions par défaut** : dépôts disparus ou archivés ; en usage `noyau` et `pile`, licences non libres (Elastic, BUSL, SSPL, Sustainable Use, FSL, PolyForm, Commons Clause, CC BY-NC/ND, licences maison interdisant la vente ou propriétaires) et dépôts sans licence. `--tout` les réintègre, avec une alerte qui dit pourquoi ils étaient écartés (« archivé », « indisponible », licence non libre).

## Licences

Détection par le texte du fichier LICENSE : on retient la licence dont le titre (ou la notice « as published by the Free Software Foundation, version 3 ») apparaît **le plus tôt** (la GPL-3 cite l'AGPL plus bas, la GPL-2 cite la « Library GPL »). Identifiant SPDX en repli. L'API GitHub prime quand elle donne un identifiant précis ; les identifiants versionnés (`CC-BY-SA-4.0`, `GPL-3.0-or-later`) sont ramenés à leur famille. Les dossiers `ee/`, `enterprise/`, `commercial/` sont signalés (open core).

Une licence libre augmentée d'une clause qui interdit la vente (« you may not sell », « non-commercial use only », « personal use only ») devient `LicenseRef-NoSale` ; un fichier qui se présente comme propriétaire ou comme contrat d'utilisateur final devient `LicenseRef-Proprietary`. Les deux sont classées non libres. Contrôle du 5 décembre 2026 : aucun des 33 textes de licence connus de GitHub ne déclenche ces règles ; sur les 130 fichiers LICENSE du catalogue alors non reconnus, 21 ont été reconnus non libres, tous vérifiés à la lecture. La mise en forme Markdown d'un fichier (titre souligné de `===`, `_Version 2.0_`) est retirée avant la recherche : sans cela, une Apache 2.0 ou une GPL-3 mises en Markdown sortaient non reconnues (3 dépôts du catalogue, dont ODK Collect ; aucun changement sur les 33 textes de GitHub).

Un fichier qui cite une licence libre puis une licence non libre devient `LicenseRef-Mixed`, classé « inconnue » : licence à lire à la main, avec une alerte dédiée. C'est le cas d'un avis de changement de licence (« les commits jusqu'à X restent sous MIT, les suivants sont sous Sustainable Use License »), d'un open core (« Apache 2.0 ou AGPL, et une licence propriétaire pour les fonctions entreprise ») ou de données tierces non commerciales jointes à un code MIT. Le sens d'un changement ne se lit pas automatiquement. Une interdiction de vente explicite reste prioritaire et classe le fichier non libre. Une clause qui *dispense* les usages non commerciaux d'une obligation (« plugins used solely for non-commercial purposes are not required to be licensed under the GPL ») n'est pas une interdiction. Contrôle du 6 décembre 2026 : aucun changement sur les 45 textes de licence connus de GitHub ; sur les 624 fichiers LICENSE dont le catalogue lit le texte (l'API ne donnant pas d'identifiant précis), 5 deviennent `LicenseRef-Mixed` et 2 faux « vente interdite » redeviennent GPL-3.0, tous vérifiés à la lecture.

Chaque licence lue garde l'empreinte de la détection qui l'a lue (`license_detector` dans `data/enrichment.jsonl`). `enrich --git` relit toute fiche lue par une autre version, sans attendre les 30 jours. Mesuré le 6 décembre 2026 : 4 139 fiches avaient été lues avant les règles du 5 décembre et jamais relues ; 17 des 624 licences lues par le texte différaient de ce que donne la détection actuelle. Neuf d'entre elles étaient affichées permissives alors que leur fichier interdit la vente, dont un logiciel de gestion locative passé à une licence non libre en février 2026. Ces 17 fiches ont été relues ; les autres le seront à la prochaine mise à jour.

| Classe | Exemples | Noyau (fork commercial) |
|---|---|---|
| permissive | MIT, Apache-2.0, BSD, ISC | Oui, garder la notice |
| copyleft-faible | LGPL, MPL-2.0, EPL-2.0 | Oui, modifications de la bibliothèque à partager |
| copyleft | GPL-2.0, GPL-3.0 | Oui en SaaS ; sources à fournir si on distribue |
| copyleft-reseau | AGPL-3.0, OSL-3.0, EUPL-1.2 | Oui, mais publier le code modifié aux utilisateurs du SaaS |
| non-libre | Elastic-2.0, BUSL-1.1, SSPL, Sustainable Use, FSL, PolyForm NC | Non sans accord de l'éditeur |
| aucune | pas de fichier LICENSE | Non : tous droits réservés |
| inconnue | licence maison | Lire le fichier ; ne vaut rien en usage `noyau` tant qu'elle n'est pas lue |

## État au 5 décembre 2026

- 4 922 dépôts après fusion des dépôts renommés sur GitHub : 3 139 vus sur opensourceprojects.dev, 1 947 sur bestgithubrepositories.com, 352 dans la liste awesome, 248 par les topics GitHub (dont 187 par eux seuls) ; 639 retenus par au moins deux sélections.
- Couverture des sitemaps : 3 205 fiches lues sur 3 205 (opensourceprojects.dev), 1 955 sur 1 955 (bestgithubrepositories.com). Avant le complément par sitemap, il en manquait 367 et 63.
- 4 922 vérifiés (git et API GitHub : licence, dernier commit, fichiers racine, étoiles, topics) ; 42 introuvables (supprimés ou devenus privés) ; 66 archivés. Étoiles connues pour 4 886 dépôts.
- Requêtes de contrôle : 18 sur 20 réussies (0,90), MRR 0,624. Le contrôle suit les dépôts renommés.

## Limites connues

- **Le catalogue penche vers l'IA et les outils de développeurs** (≈ 28 % IA & agents). Les topics GitHub ont fait entrer des logiciels métier, qui restent peu nombreux : 38 projets pour « caisse et stock », 36 pour « rendez-vous », 19 pour « formulaires », un seul outil de collecte de terrain (ODK Collect). Un score faible sur un besoin métier signifie souvent « pas dans le catalogue », pas « n'existe pas ».
- **La source par topics n'a pas de tri éditorial** : le seuil de 500 étoiles en tient lieu, et il coûte les besoins rares. Mesuré le 5 décembre 2026 : les topics `mobile-money`, `xlsform` et `kobotoolbox` ne donnent aucun dépôt actif de 500 étoiles ou plus.
- **Les descriptions sont courtes** : un dépôt mal décrit (ex. `4jean/lav_sms`, gestion scolaire, décrit sans « management ») sort mal classé. Les topics GitHub, ajoutés par l'enrichissement GraphQL, corrigent en partie : ils sont lus comme des étiquettes (un topic compte si un motif le prend dès son début, hors des étiquettes trop générales de `topics_exclus`) et ne décident du domaine que si la description ne suffit pas.
- **Les requêtes de contrôle** ont été écrites à partir de la feuille de route 2027, elle-même tirée de ce catalogue : elles mesurent la cohérence, pas la capacité à découvrir. Le journal des références ajoutera des cas indépendants. Quand le catalogue grandit, un attendu peut être dépassé par un meilleur candidat : le 5 décembre 2026, l'arrivée des topics a fait rater trois cas (école, formulaires, budget mobile) au profit de vrais concurrents. Ces concurrents ont été ajoutés aux réponses acceptées après validation par l'utilisateur ; aucun attendu d'origine n'a été retiré.
- **La taxonomie est par mots-clés** : un projet peut tomber dans un domaine voisin. Les sens connus d'un mot ambigu sont écartés au cas par cas (« long-form » ou « survey of… » ne font pas un outil de formulaires), mais d'autres restent : un formulaire PDF à remplir ou l'OCR de formulaires papier comptent encore comme « formulaires ». Les besoins (multi-étiquettes) sont plus fiables que le domaine (unique) pour chercher.
- **La licence est triée automatiquement** : ce n'est pas un avis juridique.
