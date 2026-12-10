# Recette US05 · Consulter la liste des médecins

Prérequis : API et site lancés, données fictives chargées (8 médecins, 6 spécialités).

## Sur ordinateur (fenêtre de 1440 px)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Ouvrir l'accueil | 6 tuiles de spécialités sur une ligne, puis « Nos médecins » | |
| 2 | Compter les médecins | 8 cartes, en grille de 3 colonnes, triées par nom | |
| 3 | Lire une carte | Initiales, « Dr Prénom Nom », spécialité(s), présentation (2 lignes au plus) | |
| 4 | Cliquer sur une carte | Fiche du médecin `/medecins/<id>` (disponibilités : US09) | |
| 5 | Cliquer sur la tuile « Cardiologie » | Page de recherche filtrée `/medecins?specialite=cardiologie` (US06) | |
| 6 | Administration : désactiver un médecin (US26), revenir à l'accueil | Le médecin n'est plus listé | |
| 7 | Administration : désactiver une spécialité (US25) | La tuile disparaît, la spécialité n'apparaît plus sur les cartes | |
| 8 | Arrêter l'API, recharger l'accueil | Message d'erreur et bouton « Réessayer » ; relancer l'API puis « Réessayer » | |

## Sur mobile (375 px, mode responsive des outils du navigateur)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 9 | Ouvrir l'accueil | Tuiles en 2 colonnes, médecins en 1 colonne | |
| 10 | Faire défiler | Aucun débordement horizontal, texte lisible | |
| 11 | Toucher une carte | Ouverture de la fiche du médecin | |

## API

`GET /medecins` dans `/docs` : seuls les médecins actifs, chacun avec `specialites` (actives seulement)
et `reservable` (faux si le médecin n'a pas d'horaires, RG03). Tests : `backend/tests/test_medecins_liste.py`.

| Testé par | Date | Appareil / navigateur | Résultat |
|---|---|---|---|
| | | | |
