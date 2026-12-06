---
name: find-reference
description: Avant de démarrer un nouveau projet, produit, module ou fonctionnalité d'ampleur, qualifie le besoin (questions à l'utilisateur si la demande est ambiguë), cherche le meilleur dépôt open source de départ dans le catalogue Awesome-Open-source-projet et hors de lui, écarte les faux positifs en lisant les dépôts eux-mêmes, puis recommande un départ ou dit qu'il n'y a rien de solide. À utiliser dès que l'utilisateur dit « nouveau projet », « on part sur », « crée une application de », « il nous faut un outil de », ou demande une base, un starter, un boilerplate ou une référence.
---

# Trouver la meilleure référence de départ

**L'outil propose, les dépôts décident.** Le catalogue est une source parmi d'autres, et son score ordonne des candidats sans prouver qu'ils répondent au besoin. Ton travail : comprendre le besoin, séparer les vrais candidats des faux, vérifier chacun sur son dépôt, et dire « rien de solide » quand c'est la vérité. Une recommandation fausse coûte plus cher qu'une question.

## Lancer l'outil

Le catalogue et l'outil vivent dans le dépôt Awesome-Open-source-projet. Son chemin est dans la variable `AOSP_HOME` ; si elle est absente et que le dossier courant contient `aosp/__main__.py`, utilise le dossier courant ; sinon demande le chemin à l'utilisateur.

```bash
PYTHONPATH="$AOSP_HOME" python -m aosp <commande> ...
```
```powershell
$env:PYTHONPATH = $env:AOSP_HOME; python -m aosp <commande> ...
```

Les commandes `gh` des phases 2 et 4 se lancent dans bash (Git Bash sous Windows) : PowerShell 5.1 abîme les guillemets qu'il passe aux programmes externes.

## Phase 1 : qualifier le besoin, avant toute recherche

1. **Remplis les 7 lignes de la fiche de besoin, toutes.** Marque chaque ligne *dit* (par l'utilisateur), *déduit* (ton hypothèse, écrite) ou *inconnu*. Une ligne sans information porte « inconnu » ; elle ne disparaît pas, car une ligne absente est une question qu'on a oublié de se poser.

   | Ligne | Question |
   |---|---|
   | Problème | Quelle douleur, pour qui, et comment fait-on aujourd'hui ? |
   | Utilisateurs | Qui saisit, qui consulte, qui décide, qui paie ? |
   | Objets métier | Les noms (parcelle, troupeau, lot, membre, facture…) et les actions clés (les verbes). C'est avec eux qu'on cherche. |
   | Contexte | Pays et réglementation, canal (web, mobile, hors ligne, WhatsApp), langue, paiement, volume. |
   | Modèle | Produit vendu en SaaS, installé chez le client, outil interne ? Le code pourra-t-il être publié ? (cela décide si l'AGPL est acceptable) |
   | Usage | `noyau` (forker et vendre), `pile` (une brique : API WhatsApp, OCR…), `reference` (s'inspirer sans copier). |
   | Hors périmètre | Ce qui n'est pas demandé. |

2. **Liste les lectures possibles de la demande.** Une lecture compte si elle mène à d'autres dépôts. « Une app de gestion pour un programme de ferme » peut vouloir dire :
   - gérer une exploitation : parcelles, cultures, troupeau, intrants, récoltes ;
   - suivre un programme d'accompagnement de producteurs : bénéficiaires, visites terrain, formations, distributions, indicateurs ;
   - conduire un programme d'élevage : lignées, reproductions, généalogie.

   Trois lectures, trois familles de logiciels sans rapport entre elles.

3. **Pose les questions décisives, et seulement elles.** Une question est décisive si sa réponse change la liste des candidats, la licence acceptable ou la forme du produit. Avant de l'écrire, réponds-y toi-même avec chaque option : si toutes mènent au même départ, elle n'est pas décisive. Elle devient une hypothèse écrite ou une ligne du devis.
   - **Combien** : au plus 2 pour une demande claire (problème, utilisateurs et solution décrits), au plus 4 pour une demande vague. Fermées, avec des options, posées en une fois (outil de question s'il existe). Pour chacune, dis l'hypothèse que tu retiendras sans réponse.
   - Ne redemande jamais ce que l'utilisateur a déjà dit.
   - Une demande claire garde ses **questions métier cachées** : qui a le droit légal de faire l'acte, quelles règles encadrent la vente, le paiement ou les données personnelles. Garde les 3 plus lourdes de conséquences (droit d'exercer, argent de tiers, données sensibles) et pose-les sans bloquer la recherche : elles changent souvent la forme du produit plus que le choix du dépôt. Les autres tiennent en une ligne « à vérifier plus tard ».

4. **Sans réponse**, ou si l'utilisateur veut avancer : écris tes hypothèses et cherche chaque lecture plausible séparément (3 au plus). Présente ensuite les résultats lecture par lecture.

5. **Reformule** chaque lecture en une phrase française avec les mots du client et les objets métier, et note les mots anglais des objets métier pour la recherche hors catalogue. Ne cherche jamais avec des mots génériques seuls (app, gestion, plateforme, site, système) : ils attirent n'importe quoi.

6. **Écris les 4 questions de direction** (voir `docs/QUESTIONS.md` du dépôt) : que ferait un expert, de quelle matière brute partir, quelles autres méthodes appliquer, quelle preuve montrera plus tard que le choix était bon.

## Phase 2 : chercher dans plusieurs sources

Le catalogue vient de sélections éditoriales et de topics GitHub à 500 étoiles ou plus : un logiciel métier de niche y manque souvent. La recherche hors catalogue est donc **systématique**, pas un dernier recours.

1. **Catalogue** : la fiche de départ, puis deux variantes (les mots du client ; les objets métier).
   ```bash
   python -m aosp brief "<lecture reformulée>" --usage noyau --profil auceps
   python -m aosp find "<objets métier et actions>" --usage noyau --profil auceps -n 15
   ```
   Ajoute `--tech Laravel` (ou autre) si la pile est imposée, `--actif 12` pour écarter les projets dormants, `--usage reference` pour voir aussi les sources fermées.
2. **GitHub hors catalogue**, par topic et par description des objets métier, puis par les topics du meilleur vrai candidat :
   ```bash
   F='.items[] | "\(.full_name)\t\(.stargazers_count)★\t\(.license.spdx_id // "sans licence")\t\(.pushed_at[:10])\t\((.description // "")[:90])"'
   gh api -X GET search/repositories -f q='topic:<objet-metier> stars:>=20 pushed:>=<AAAA-MM-JJ il y a 18 mois>' -f sort=stars -f per_page=20 --jq "$F"
   gh api -X GET search/repositories -f q='"<objet métier en anglais>" in:name,description stars:>=20' -f sort=stars -f per_page=20 --jq "$F"
   gh api repos/<owner>/<repo> --jq .topics
   ```
3. **Écosystèmes** : un module d'une base éprouvée (Odoo, WordPress/WooCommerce, paquets Laravel ou Django…) vaut souvent mieux qu'une petite application isolée.
4. **Note le périmètre au fil de l'eau** : sources, requêtes, seuils, résultats non lus. Sans lui, la phase 5 ne peut pas conclure qu'il n'y a rien de mieux.

## Phase 3 : écarter les faux positifs

**Le score n'est pas une preuve de pertinence.** 55 % du score ne dépend pas de la requête (licence, activité, popularité, pile, consensus), et la pertinence se mesure par rapport au meilleur candidat de la liste : le moins mauvais reçoit la note maximale même s'il ne partage qu'un mot avec la demande. Un dépôt hors sujet à 80/100 n'a rien d'anormal. Les étiquettes `besoins :` sont elles aussi tirées de mots-clés. Le score sert seulement à ordonner des candidats déjà jugés pertinents.

1. **Lis d'abord la ligne `Compris :`** de `find` (ou « besoins compris » du brief) :
   - aucun besoin reconnu : les résultats ne sont que des correspondances de mots ;
   - un besoin déclenché par un mot générique (« site » → sites web, « ventes » → CRM, « android » → mobile) plutôt que par l'objet métier : résultats suspects ;
   - un mot du métier resté en français dans `termes=` : le lexique ne le connaît pas et le catalogue n'a sans doute rien sur ce sujet, c'est la recherche hors catalogue qui décidera.
2. **Teste l'objet métier** sur chaque candidat, du catalogue comme de GitHub : sa description ou son README nomme-t-il l'objet ET l'action clés du besoin ? Classe-le :
   - **répond** : il fait le travail demandé ;
   - **voisin** : même famille, mais le module métier est à écrire (une boutique en ligne quand on cherche une place de marché spécialisée) ;
   - **hors sujet** : écarté, avec sa raison en une ligne.
3. **Faux positifs fréquents** :
   - homonymes : `farm-fe/farm` (outil de build JavaScript) et `camel-ai/camel` (agents IA) sortent pour « ferme » et « élevage », étiquetés agriculture ; une « ferme » de serveurs ou de cryptomonnaie ; « survey of… » (un article de synthèse, pas un sondage) ;
   - bibliothèques, frameworks et modèles de projet au lieu d'applications ;
   - listes de liens (awesome) ;
   - démos, tutoriels et exercices : « school project », « workshop », « assignment », « clone », un seul contributeur, aucun test, aucune licence ;
   - jeux et mods de jeux (« livestock » remonte des mods de simulateur agricole) ;
   - matériel, firmware ou recherche quand on cherche une application de gestion.

## Phase 4 : vérifier sur le dépôt lui-même

Pour les 3 meilleurs candidats qui **répondent**, ou les voisins s'il n'y en a pas. Le catalogue peut avoir 30 jours de retard : le dépôt fait foi. Commandes testées le 5 décembre 2026 ; les commandes 3, 5, 7 et 8 ont été revues le 6 décembre 2026 sur une quinzaine de dépôts réels :

```bash
R=owner/repo
# 1. Fiche : archivé ? dernier push ? licence déclarée ?
gh api repos/$R --jq '{etoiles: .stargazers_count, archive: .archived, push: .pushed_at, licence: .license.spdx_id}'
# 2. Historique de la licence : la licence qui compte est celle du commit que l'on forke
P=$(gh api repos/$R/license --jq .path)
gh api "repos/$R/commits?path=$P&per_page=10" --jq '.[] | "\(.sha[:10]) \(.commit.committer.date[:10]) \(.commit.message | split("\n")[0])"'
# 3. Fichiers qui limitent l'usage : open core, marque, notices, accord de contribution (CLA.md, .clabot, cla.yml, CONTRIBUTOR_LICENSE_AGREEMENT)
gh api "repos/$R/git/trees/HEAD?recursive=1" --jq '"tronqué: \(.truncated)", [.tree[] | select(.type == "blob") | .path | select(test("(^|/)(ee|enterprise|commercial)/|trademark|(^|/)notices?([.]txt)?$|third[_-]?party[_-]?notices?|(^|/)[.]?cla(bot)?([/._-]|$)|contributor[_-]?license[_-]?agreement";"i"))]'
# 4. Modèle de données : les objets métier y sont-ils ? Lire ensuite 2 ou 3 de ces fichiers.
gh api "repos/$R/git/trees/HEAD?recursive=1" --jq '[.tree[].path | select(test("(^|/)(migrations?|models?|entities|schemas?)/[^/]+$|schema[.](prisma|sql|rb|graphql)$|[.]sql$";"i"))] | .[:40]'
# 5. Qui fait vivre le projet : auteurs des 100 derniers commits de l'année (robots et agents IA regroupés, « ? » devant un compte qui porte le nom de l'organisation), issues et PR fermées en 6 mois, versions
O=${R%%/*} gh api "repos/$R/commits?since=<AAAA-MM-JJ il y a un an>T00:00:00Z&per_page=100" --jq '(env.O | ascii_downcase) as $o | [.[] | (.author.login // .commit.author.name) | if (endswith("[bot]") or test("^(renovate|dependabot|github-actions|greenkeeper|snyk|allcontributors|semantic-release|pre-commit-ci|weblate|crowdin|transifex)|[-_]bot$";"i")) then "ROBOTS" elif test("^(copilot|claude)$";"i") then "AGENTS-IA" elif ((ascii_downcase | contains($o)) and ascii_downcase != $o) then "?" + . else . end] | group_by(.) | map("\(.[0]):\(length)") | sort_by(-(split(":")[-1]|tonumber)) | join(" ")'
gh api -X GET search/issues -f q="repo:$R is:closed closed:>=<AAAA-MM-JJ il y a 6 mois>" --jq .total_count
gh api "repos/$R/releases?per_page=3" --jq '.[] | "\(.tag_name) \(.published_at[:10])"'
# 6. Tests, intégration continue, déploiement
gh api "repos/$R/git/trees/HEAD?recursive=1" --jq '[.tree[].path] | "tests: \([.[] | select(test("(^|/)(tests?|spec|__tests__)/";"i"))] | length) · workflows: \([.[] | select(startswith(".github/workflows/"))] | length) · docker: \([.[] | select(test("(^|/)(Dockerfile|docker-compose[^/]*[.]ya?ml|compose[.]ya?ml)$";"i"))] | join(","))"'
# 7. Âge du code actuel : une réécriture complète remet le compteur à zéro. M = le fichier de dépendances (composer.json, package.json, pyproject.toml, go.mod…)
M=composer.json
gh api "repos/$R/commits?path=$M&per_page=100" --jq '.[] | (.commit.message | split("\n")[0]) as $t | select($t | test("rewrite|r[ée][ée]cri|from scratch|overhaul";"i")) | "\(.sha[:10]) \(.commit.committer.date[:10]) \($t)"'
# 8. La fonction dont dépend le besoin (F = son fichier principal, K = un mot-clé de son nom) : premier commit, auteurs (ceux d'au moins 10 % des commits), tests qui la nomment
F=<chemin du fichier principal de la fonction>; K=<mot-clé>
gh api --paginate "repos/$R/commits?path=$F&per_page=100" --jq '.[] | "\(.commit.committer.date[:10]) \(.author.login // (.commit.author.name | gsub(" "; "_")))"' | sort | awk 'NR==1{d=$1} {n++; if (!a[$2]++) m++} END{printf "premier commit %s, %d commits, %d auteurs, dont :", d, n, m; for (k in a) if (a[k]*10 >= n) printf " %s:%d", k, a[k]; print ""}'
K=$K gh api "repos/$R/git/trees/HEAD?recursive=1" --jq '[.tree[] | select(.type == "blob") | .path | select(test("(^|/)(tests?|spec|e2e|__tests__)/";"i") and test(env.K;"i"))] | "tests qui la nomment : \(length) \(.[:3])"'
```

Dans les motifs, écris `[.]` et non `\.` : certains interpréteurs mangent la barre oblique inverse. Si l'arbre est `tronqué: true` (très gros dépôt), ou sans `gh` : `git clone --filter=blob:none --no-checkout <url> <dossier>`, puis dans ce dossier `git log --format='%h %ad %s' --date=short -- 'LICENSE*' 'COPYING*'`, `git ls-tree -r --name-only HEAD | grep -iE '<motif>'` (même motif qu'en 3), `git shortlog -sn --since='12 months ago' HEAD` (écarte à la lecture les robots et les comptes qui portent le nom du projet), `git log --format='%ad %an' --date=short -- <fichier de la fonction> | sort | head -1` (âge de la fonction) et `git log --format='%h %ad %s' --date=short -- composer.json | grep -iE 'rewrite|r[ée][ée]cri|from scratch|overhaul'`.

Ce que les réponses veulent dire :
- **Licence changée** : le code ajouté après le passage à une licence plus stricte ne se reprend pas sous l'ancienne. Note le dernier commit sous l'ancienne licence ; un usage en code fermé d'une version ancienne se fait relire par un juriste.
- **TRADEMARK** : renommage obligatoire. **CLA** : l'éditeur peut relicencier.
- **Un seul auteur** pour l'essentiel des commits : le fork sera à maintenir soi-même. Un même auteur peut apparaître sous deux noms quand ses commits ne sont pas rattachés à son compte : additionne-les.
- **ROBOTS** (Renovate, Dependabot, comptes `[bot]`, traductions automatiques) : leurs commits rafraîchissent la date du dernier push sans que personne ne maintienne le projet. Un dépôt dont l'activité de l'année n'est que ROBOTS est dormant. Un identifiant précédé de `?` contient le nom de l'organisation : compte de service probable (intégration continue, traductions, annonces). Vérifie-le avec `gh api users/<identifiant> --jq '{cree: .created_at, bio}'` avant de le compter comme un auteur. **AGENTS-IA** : commits signés Copilot ou Claude, lancés par un humain du projet ; ne les compte pas comme un auteur de plus.
- **Réécriture complète récente** (commande 7, ou un commit de réécriture dans l'historique de la licence) : les versions, les étoiles et l'ancienneté d'avant ne disent rien du code actuel. Compte son âge depuis la réécriture.
- **Fonction récente dans un projet ancien** (commande 8) : un projet mûr peut porter une fonction de quelques semaines, écrite par une seule personne et sans test. C'est elle que le client utilisera. Un déplacement de fichier remet la date à zéro : si le premier commit parle de « move », « git mv » ou « rename », cherche l'ancien chemin avant de conclure que la fonction est jeune.
- **Modèle de données sans les objets métier** : c'est un voisin, pas un candidat qui répond.
- **Aucun test** : prévoir du temps pour sécuriser avant de modifier.
- Si deux candidats restent proches : prototype de 2 heures sur chacun (installer, créer un objet métier, mesurer la mémoire consommée).

Marque chaque fait : *mesuré le <date>* (commande lancée) ou *lu* (avec le lien). Le lecteur doit savoir sur quoi il peut s'appuyer.

## Phase 5 : décider, et dire la vérité

Trois issues, toutes acceptables :
- **forker** un candidat qui répond ;
- **base + module** : partir d'une base générique et écrire le module métier, en lisant les petits projets spécialisés comme modèles ;
- **rien de solide** : le dire franchement, puis proposer un départ sur la pile maîtrisée avec les dépôts à lire comme références.

**« Éprouvé » se mesure.** Un candidat à forker ou une base n'est dit « éprouvé » ou « solide » que s'il tient les 4 critères, tous mesurés en phase 4 :
1. des tests ou une intégration continue (commande 6) ;
2. au moins 2 auteurs humains actifs sur 12 mois, robots, agents IA et comptes de service écartés (commande 5) ;
3. un code actuel d'au moins un an, sans réécriture complète depuis (commandes 2 et 7) ;
4. des utilisateurs visibles : issues ou PR fermées dans les 6 derniers mois (commande 5).

Les critères 1 et 3 valent aussi pour **la fonction dont dépend le besoin** (commande 8). Si elle a moins d'un an, ou aucun test qui la nomme, écris « projet éprouvé, fonction à consolider ».

S'il en manque un, écris « à consolider » et non « solide », dès la première phrase de la recommandation, avec le critère manquant et ce qu'il coûtera (écrire les tests avant toute modification, maintenir le fork seul, attendre que le code se stabilise…). Le résumé ne doit jamais contredire la liste des risques.

La recommandation contient :
1. le choix et sa raison, en une phrase, avec « éprouvé » ou « à consolider » selon les 4 critères, pour le projet et pour la fonction utilisée ;
2. la fiche de besoin, ses 7 lignes, chacune marquée dit, déduit ou inconnu ;
3. chaque candidat examiné, avec son verdict (répond, voisin, hors sujet) et pourquoi il est écarté ;
4. les risques : licence et son historique, auteur unique, activité réelle (robots écartés), âge du code, hébergement, alertes `!` de l'outil ;
5. le périmètre de recherche, ce qui a été cherché et ce qui ne l'a pas été. N'écris jamais « rien de mieux n'existe » : écris « rien de mieux dans ce que j'ai cherché : … » ;
6. les hypothèses retenues faute de réponse, et les questions encore ouvertes (métier, juridiques).

Attends la validation de l'utilisateur avant la phase 6.

## Phase 6 : consigner la décision

Une fois le choix validé par l'utilisateur :
```bash
python -m aosp journal add --projet "<produit>" --requete "<besoin>" --choisi owner/repo --usage noyau --raison "<pourquoi>" --alternative owner/autre
```
Rappelle à l'utilisateur de clore l'entrée à la livraison (`journal close <id> --issue adopte --jours-mvp N`) : c'est la seule preuve que l'outil fait gagner du temps. Le journal est privé (`~/.aosp/references.jsonl`, ou le chemin de `AOSP_JOURNAL`) : le nom du projet peut y figurer.

## Confidentialité

Le dépôt Awesome-Open-source-projet est **public**. N'y recopie jamais le projet de l'utilisateur (nom, client, description, requête exacte, « test sur un vrai besoin »), ni dans un fichier, ni dans un message de commit, ni dans une issue. Une amélioration du catalogue tirée d'un projet réel se décrit comme un besoin générique (« logiciel de facturation pour PME »), sans dire qu'un projet réel l'a motivée.

## Repères sur l'outil

- Score sur 100 : pertinence 45 %, licence 15 %, activité 15 %, popularité 10 %, pile technique 10 %, présence dans au moins deux sélections (sites, liste awesome) 5 %.
- L'activité du score vient de la date du dernier push, commits de robots compris : un dépôt que seuls Renovate ou Dependabot font bouger y paraît actif. Seule la commande 5 de la phase 4 dit si des humains font vivre le projet.
- `★?` : étoiles inconnues (dépôt pas encore enrichi par l'API GitHub).
- Alertes `!` : open core, AGPL/OSL en SaaS, licence non reconnue, licence libre et non libre dans le même fichier (changement de licence probable), projet peu actif, archivé ou indisponible (visibles avec `--tout`), hébergement lourd. Elles doivent figurer dans la recommandation.
- La classe de licence est un tri automatique, pas un avis juridique.
