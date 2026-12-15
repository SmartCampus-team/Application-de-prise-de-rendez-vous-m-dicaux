# Recette US13 · Consulter mes rendez-vous à venir (BF11, RG08)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `hamza.idrissi@atlas-sante.test` (aucun rendez-vous) → menu « Mes rendez-vous » | Onglet « À venir » : « Vous n'avez aucun rendez-vous à venir. » et « Prendre rendez-vous » | |
| 2 | Accueil | Encart « Votre prochain rendez-vous » : « Aucun rendez-vous à venir. » | |
| 3 | Réserver chez Dr Salma Benali dans 3 jours, puis chez Dr Nadia Tazi demain | — | |
| 4 | Mes rendez-vous | Dr Nadia Tazi d'abord, puis Dr Salma Benali (du plus proche au plus lointain) | |
| 5 | Lire une carte | Médecin, spécialité, date, heure de début et de fin, motif, statut « À venir » | |
| 6 | Accueil | L'encart montre le rendez-vous de demain avec Dr Nadia Tazi et « Voir mes rendez-vous » | |
| 7 | Connexion `patient@atlas-sante.test` (données de US14) → Mes rendez-vous | Le rendez-vous avec Dr Leila Chraibi, dans moins de 3 heures, affiche « Moins de 3 heures avant le rendez-vous : … appelez le secrétariat au 05 00 00 00 00. » et aucun bouton (RG08) | |
| 8 | Connexion médecin, secrétaire ou administrateur → `/mes-rendez-vous` | « Accès refusé » | |

La règle des 3 heures est vérifiée à la minute près par `test_rg08_modifiable_seulement_a_plus_de_3_heures`
(3 h 01 : modifiable ; 3 h 00 et 2 h 59 : non). Les boutons Modifier et Annuler arrivent avec US16 et US15.

Tests automatiques : `backend/tests/test_mes_rendez_vous.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
