# Recette US24 · Rechercher un patient et consulter sa fiche (BF16)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. Patients : Sara Bennani (0600000001),
Hamza Idrissi, Imane Kettani, Nora Fassi, Rachid Bennis.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `secretaire@atlas-sante.test` → « Rechercher un patient » | Page de recherche, curseur dans le champ, « Saisissez au moins 2 caractères. » | |
| 2 | Saisir `benn` | Sara Bennani puis Rachid Bennis (triés par nom), avec téléphone, e-mail et prochain rendez-vous ; l'adresse contient `?q=benn` | |
| 3 | Saisir `BÉNNANI SARA`, puis `sara bennani` | Sara Bennani dans les deux cas (accents, majuscules et ordre ignorés) | |
| 4 | Saisir `06 00 00 00 01`, puis `0600000001`, puis `+212 600000001` | Sara Bennani à chaque fois | |
| 5 | Saisir `hamza.idrissi@` | Hamza Idrissi | |
| 6 | Saisir `zzz` | « Aucun patient ne correspond à « zzz ». » | |
| 7 | Rechercher `sara` → « Voir la fiche » | Coordonnées (téléphone cliquable, e-mail), « Rendez-vous à venir » (Dr Leila Chraibi, motif) et « Historique » : Terminé, Absent, Annulé, et le rendez-vous passé d'hier clos en « Terminé » (RG11) | |
| 8 | « Voir le détail » d'un rendez-vous | Détail et historique des actions (T11) | |
| 9 | Retour du navigateur deux fois, ou « ← Retour à la recherche » | Les mêmes résultats de recherche | |
| 10 | Administrateur : désactiver Hamza (US27) ; secrétariat : chercher `hamza` | Badge « Compte désactivé » ; la fiche reste consultable | |
| 11 | Mobile (375 px) | Résultats l'un sous l'autre, lisibles sans défilement horizontal | |
| 12 | Connexion patient, médecin ou administrateur → `/espace-secretariat/patients` | « Accès refusé » | |

Tests automatiques : `backend/tests/test_patients_secretariat.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
