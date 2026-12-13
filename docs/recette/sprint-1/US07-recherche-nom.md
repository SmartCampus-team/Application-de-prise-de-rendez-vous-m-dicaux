# Recette US07 · Rechercher un médecin par nom

Prérequis : données fictives chargées.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Page « Trouver un médecin », saisir `b` | « Saisissez au moins 2 caractères. », aucune recherche lancée | |
| 2 | Saisir `be` | Médecins dont le nom contient « be » (Benali, Berrada), adresse `…?q=be` | |
| 3 | Saisir `benali` | Dr Salma Benali | |
| 4 | Saisir `BÉNALI` | Toujours Dr Salma Benali (majuscules et accents ignorés) | |
| 5 | Saisir `salma benali` puis `benali salma` | Dr Salma Benali dans les deux cas | |
| 6 | Saisir `amrani` | Dr Youssef El Amrani (nom partiel) | |
| 7 | Choisir la spécialité « Cardiologie » avec `be` | Benali et Berrada seulement (les deux filtres se combinent) | |
| 8 | Saisir `xyzw` | « Aucun médecin ne correspond… » | |
| 9 | Effacer la saisie | Retour à la liste complète, `q` retiré de l'adresse | |
| 10 | Mobile (375 px) | Barre de recherche pleine largeur au-dessus de la liste des spécialités | |

Tests automatiques : `backend/tests/test_medecins_recherche_nom.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
