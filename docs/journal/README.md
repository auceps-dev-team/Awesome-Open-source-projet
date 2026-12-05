# Journal des références

La question 4 (« quelle preuve ni toi ni moi ne pourrons fournir ? ») a une réponse honnête : **personne ne peut prouver aujourd'hui** que ce catalogue fera gagner du temps. Seuls les projets livrés le diront. Ce journal en garde la trace.

**Le journal est privé.** Il nomme vos projets ; il ne vit donc pas dans ce dépôt public, mais dans `~/.aosp/references.jsonl` (Windows : `%USERPROFILE%\.aosp\references.jsonl`), une décision par ligne. Pour le partager en équipe, pointez la variable `AOSP_JOURNAL` vers un fichier d'un dépôt **privé**. `journal add` et `journal close` refusent d'écrire si le journal se trouve dans ce dépôt.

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

Les références **adoptées** deviennent automatiquement des requêtes de contrôle dans `python -m aosp eval`, sur votre machine : si une mise à jour du classement fait disparaître une référence qui a fait ses preuves, le contrôle échoue. La CI publique, qui n'a pas le journal, ne les voit pas.

Ce qui reste public : le code, le catalogue et `eval/golden.json`. N'y écrivez pas le nom, le client ou la description d'un projet réel : pour qu'un cas réel devienne un cas de contrôle public, reformulez-le en besoin générique.
