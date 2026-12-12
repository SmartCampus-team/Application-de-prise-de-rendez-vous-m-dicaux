# Recette US25 · Gérer les spécialités médicales

Prérequis : données fictives chargées. Compte : `admin@atlas-sante.test` / `AtlasSante2026!`.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Se connecter avec le compte administrateur | Arrivée sur `/admin/specialites`, menu « Administration » à gauche | |
| 2 | Lire la liste | 6 spécialités, avec leur nombre de médecins et leur état « Active » | |
| 3 | Ajouter « Rhumatologie » | « « Rhumatologie » ajoutée. », ligne avec 0 médecin | |
| 4 | Ajouter « cardiologie » | « Cette spécialité existe déjà. » | |
| 5 | Renommer Rhumatologie en « Rhumatologie adulte » | Nouveau nom affiché ; l'adresse de recherche `?specialite=rhumatologie` reste valable | |
| 6 | Supprimer Rhumatologie adulte (0 médecin) → « Oui, supprimer » | Ligne supprimée | |
| 7 | Pédiatrie (1 médecin) | Pas de bouton « Supprimer » : seulement « Désactiver » | |
| 8 | Désactiver Pédiatrie | État « Désactivée » ; sur l'accueil, la tuile Pédiatrie a disparu et Dr Tazi n'affiche plus cette spécialité | |
| 9 | Recherche patient `/medecins?specialite=pediatrie` | Aucun médecin | |
| 10 | Réactiver Pédiatrie | La tuile réapparaît | |
| 11 | Dans `/docs`, `DELETE /admin/specialites/{id de Pédiatrie}` | 409 « … désactivez-la au lieu de la supprimer. » | |
| 12 | Se connecter en secrétaire et ouvrir `/admin/specialites` | « Accès refusé » | |
| 13 | Mobile (375 px) | Menu en onglets au-dessus, chaque spécialité en carte | |

Tests automatiques : `backend/tests/test_admin_specialites.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
