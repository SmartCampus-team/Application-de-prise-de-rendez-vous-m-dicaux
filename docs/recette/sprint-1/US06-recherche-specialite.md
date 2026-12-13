# Recette US06 · Rechercher un médecin par spécialité

Prérequis : données fictives chargées (Cardiologie : Dr Benali, Dr Berrada, Dr Lahlou).

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Accueil → tuile « Cardiologie » | Page « Cardiologie », « 3 médecins trouvés », adresse `/medecins?specialite=cardiologie` | |
| 2 | Changer la liste « Spécialité » pour « Pédiatrie » | Titre « Pédiatrie », 1 médecin, adresse mise à jour | |
| 3 | Bouton **Retour** du navigateur | Retour à Cardiologie avec ses 3 médecins | |
| 4 | Copier l'adresse, l'ouvrir dans un nouvel onglet | Même résultat filtré (partage du lien) | |
| 5 | Choisir « Toutes les spécialités » | « 8 médecins trouvés », paramètre retiré de l'adresse | |
| 6 | Saisir `/medecins?specialite=inconnue` | « 0 médecin trouvé », message « Aucun médecin ne correspond… » et bouton « Voir tous les médecins » | |
| 7 | Cliquer sur « Voir tous les médecins » | Les 8 médecins | |
| 8 | Administration : désactiver « Pédiatrie » (US25), recharger | Pédiatrie absente de la liste ; `/medecins?specialite=pediatrie` ne renvoie aucun médecin | |
| 9 | Mobile (375 px) | Liste « Spécialité » pleine largeur, cartes sur 1 colonne | |

Tests automatiques : `backend/tests/test_medecins_specialite.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
