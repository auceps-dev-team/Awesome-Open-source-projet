---
name: find-reference
description: Avant de démarrer un nouveau projet, produit, module ou fonctionnalité d'ampleur, trouve dans le catalogue Awesome-Open-source-projet le meilleur dépôt open source de départ (besoin, technologie, licence, activité) et structure la décision par les 4 questions de direction. À utiliser dès que l'utilisateur dit « nouveau projet », « on part sur », « crée une application de », « il nous faut un outil de », ou demande une base, un starter, un boilerplate ou une référence.
---

# Trouver la meilleure référence de départ

Le catalogue et l'outil vivent dans le dépôt Awesome-Open-source-projet. Son chemin est dans la variable `AOSP_HOME` ; si elle est absente et que le dossier courant contient `aosp/__main__.py`, utilise le dossier courant ; sinon demande le chemin à l'utilisateur.

Commande de base (bash) :
```bash
PYTHONPATH="$AOSP_HOME" python -m aosp <commande> ...
```
PowerShell :
```powershell
$env:PYTHONPATH = $env:AOSP_HOME; python -m aosp <commande> ...
```

## Étapes (dans l'ordre, sans en sauter)

1. **Reformuler le besoin** en une phrase française simple, avec les mots du client (ex. « facturation et devis pour PME avec paiement Mobile Money »). Repérer l'usage visé :
   - `noyau` : on forke et on vend (par défaut pour un produit) ;
   - `pile` : on cherche une brique (API WhatsApp, OCR, transcription…) ;
   - `reference` : on veut s'inspirer d'un modèle de données ou d'une interface sans copier.
2. **Répondre aux 4 questions de direction** avant de chercher, en quelques lignes chacune (voir `docs/QUESTIONS.md` du dépôt) :
   1. Que ferait un expert dans le domaine ?
   2. De quelle matière brute je pars ?
   3. Quelles méthodes autres que celles demandées j'applique ?
   4. Quelle preuve, que ni moi ni l'utilisateur ne pouvons fournir aujourd'hui, montrera que c'est réussi ?
3. **Lancer la fiche de départ**, puis une variante :
   ```bash
   python -m aosp brief "<besoin>" --usage noyau --profil auceps
   python -m aosp find "<besoin reformulé autrement>" --usage noyau --profil auceps -n 15
   ```
   Ajouter `--tech Laravel` (ou autre) si la pile est imposée, `--actif 12` pour écarter les projets dormants, `--usage reference` pour voir aussi les sources fermées.
4. **Vérifier les 3 premiers candidats** au-delà du catalogue : ouvrir le dépôt, lire le LICENSE du commit visé, chercher les dossiers `ee/`, `enterprise/`, les mentions d'attribution obligatoires, regarder la date des dernières issues fermées. Le catalogue peut avoir jusqu'à 30 jours de retard.
5. **Recommander** un candidat, en une phrase de pourquoi, avec les risques (licence, activité, hébergement) et les deux alternatives. Si aucun score ne dépasse 70, le dire et proposer une recherche hors catalogue avant d'envisager un départ de zéro.
6. **Consigner la décision** une fois validée par l'utilisateur :
   ```bash
   python -m aosp journal add --projet "<produit>" --requete "<besoin>" --choisi owner/repo --usage noyau --raison "<pourquoi>" --alternative owner/autre
   ```
   Rappeler à l'utilisateur de clore l'entrée à la livraison (`journal close <id> --issue adopte --jours-mvp N`). C'est la seule preuve que l'outil fait gagner du temps.
   Le journal est privé (`~/.aosp/references.jsonl`, ou le chemin de `AOSP_JOURNAL`) : le nom du projet peut y figurer.
7. **Confidentialité** : le dépôt Awesome-Open-source-projet est **public**. N'y recopier jamais le projet de l'utilisateur (nom, client, description, requête exacte, « test sur un vrai besoin »), ni dans un fichier, ni dans un message de commit, ni dans une issue. Une amélioration du catalogue tirée d'un projet réel se décrit comme un besoin générique (« logiciel de facturation pour PME »), sans dire qu'un projet réel l'a motivée.

## Lire les résultats

- Score sur 100 = pertinence 45 %, licence 15 %, activité 15 %, popularité 10 %, pile technique 10 %, présence dans au moins deux sélections (sites, liste awesome) 5 %.
- `★?` : étoiles inconnues (dépôt vu seulement sur opensourceprojects.dev, pas encore enrichi par l'API GitHub).
- Alertes `!` : open core, AGPL/OSL en SaaS, licence non reconnue, projet peu actif, hébergement lourd. Elles doivent apparaître dans la recommandation.
- La classe de licence est un tri automatique, pas un avis juridique.
