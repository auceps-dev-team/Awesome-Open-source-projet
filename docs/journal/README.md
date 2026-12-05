# Journal des références

La question 4 (« quelle preuve ni toi ni moi ne pourrons fournir ? ») a une réponse honnête : **personne ne peut prouver aujourd'hui** que ce catalogue fera gagner du temps. Seuls les projets livrés le diront. Ce journal en garde la trace.

Fichier : [`references.jsonl`](references.jsonl), une décision par ligne.

```bash
# au démarrage d'un projet, une fois la référence validée
python -m aosp journal add --projet "Projet exemple" --requete "facturation et devis pour PME" \
  --choisi InvoiceShelf/InvoiceShelf --usage noyau --raison "Laravel, modèle de données complet" --alternative al1abb/invoify

# à la livraison du MVP (ou à l'abandon)
python -m aosp journal close 1 --issue adopte --jours-mvp 24 --note "Les PDF et les relances ont servi tels quels"

# bilan
python -m aosp journal stats
```

| Champ | Sens |
|---|---|
| `issue` | `adopte` (la référence a servi de base), `abandonne` (projet arrêté), `remplace` (on a changé de référence en cours de route) |
| `jours_mvp` | Jours calendaires entre `date` et la première version utilisable par un client |
| `note` | Ce qui a réellement servi, ce qui a dû être réécrit |

Les références **adoptées** deviennent automatiquement des requêtes de contrôle dans `python -m aosp eval` : si une mise à jour du classement fait disparaître une référence qui a fait ses preuves, le contrôle échoue.

Le journal démarre vide : chaque `python -m aosp journal add` y ajoute une décision. Dans ce dépôt public, une décision consignée devient publique au commit suivant.
