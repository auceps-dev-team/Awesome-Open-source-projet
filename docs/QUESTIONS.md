# Les 4 questions de direction

Ces quatre questions sont **absolues et toujours présentes**. On y répond par écrit avant de commencer une tâche, et on revient à la quatrième avant de dire qu'elle est terminée. Cela vaut pour un humain comme pour Claude Code, pour un nouveau produit comme pour une modification de ce dépôt.

| # | Question | Ce qu'on attend comme réponse | Où elle vit dans l'outil |
|---|---|---|---|
| 1 | **Que ferait un expert dans le domaine pour résoudre ce problème ?** | La démarche d'un professionnel aguerri, pas la première idée venue. Pour un nouveau produit : partir du meilleur existant, vérifier la licence, lire le modèle de données, chiffrer l'hébergement, décider vite. | Section 1 de `python -m aosp brief` (candidats comparés) |
| 2 | **De quelle matière brute partir ?** | Les données, dépôts, documents et contraintes réelles disponibles. Nommer les fichiers, les dépôts, les chiffres. | Section 2 du brief (dépôts, déploiement, hébergement) + profil d'équipe `data/profils/` |
| 3 | **Quelles méthodes autres que celles demandées appliquer ?** | Au moins deux méthodes de contrôle ou d'exploration en plus de la consigne (prototype chronométré, lecture des issues, recherche hors catalogue, tests, mesure). | Section 3 du brief ; `python -m aosp eval` pour le dépôt lui-même |
| 4 | **Quelle sera la preuve, que ni toi ni moi ne pourrons fournir, que la tâche est accomplie ?** | Ce qui ne se démontre pas aujourd'hui : l'usage réel, le client qui paie, le temps gagné mesuré après coup. On le dit, et on met en place de quoi le mesurer. | Section 4 du brief + [journal des références](journal/README.md) |

## Réponses pour ce dépôt lui-même

1. **Expert.** Un ingénieur données ferait un pipeline reproductible (collecte → normalisation → enrichissement → index), testé sur des pages figées, mis à jour automatiquement, avec un moteur de recherche qui explique ses scores. Il éviterait les dépendances pour que l'outil tourne partout.
2. **Matière brute.** Les 3 197 fiches d'opensourceprojects.dev et les 1 892 de bestgithubrepositories.com collectées le 4 décembre 2026, la structure HTML des deux sites (pages figées dans `tests/fixtures/`), les métadonnées Git de chaque dépôt (licence, dernier commit, fichiers racine), et les contraintes d'Auceps (profil `auceps`).
3. **Autres méthodes.** Tests sur pages figées, requêtes de contrôle avec taux de réussite mesuré (`eval/golden.json`), détection de licence par le texte puis par l'API GitHub, signalement de l'open core, mise à jour hebdomadaire par GitHub Actions, contrôle de santé des collecteurs (une page 1 vide fait échouer la collecte).
4. **Preuve impossible aujourd'hui.** Que l'outil fasse réellement gagner du temps sur les projets de 2027, et que les collecteurs survivent aux refontes des deux sites. Le journal mesure la première (adoption, jours jusqu'au MVP) ; l'Action hebdomadaire révèle la seconde.
