# Recette US21 · Consulter le planning de tous les médecins (BF15, écran 12)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. Dr Salma Benali a des rendez-vous le prochain
mercredi à 15:00 (Nora Fassi) et le prochain jeudi à 16:00 (Rachid Bennis) ; Sara Bennani en a un chez Dr Leila
Chraibi dans environ 2 heures.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `secretaire@atlas-sante.test` | Espace secrétariat : planning d'aujourd'hui (pastille « Aujourd'hui »), une colonne par médecin actif avec ses spécialités, puis « Dernières actions sur les rendez-vous » | |
| 2 | Lire la colonne de Dr Leila Chraibi | Rendez-vous de Sara Bennani : heure, statut « À venir », motif « Suivi après la consultation » ; créneaux passés pâlis | |
| 3 | Lire le résumé sous la date | « N rendez-vous · N créneaux libres à venir · N annulation(s) », cohérent avec la grille | |
| 4 | « › » jusqu'au prochain mercredi | Colonne Dr Salma Benali : Nora Fassi à 15:00 ; l'adresse contient `?date=…` | |
| 5 | Choisir un jour dans le calendrier, puis un dimanche | Le planning de ce jour ; le dimanche, « Pas de consultation » dans chaque colonne (le samedi, seule Dr Nadia Tazi consulte, le matin) | |
| 6 | Spécialité « Cardiologie » | Seuls les cardiologues ; la liste « Médecin » ne propose plus qu'eux | |
| 7 | Médecin « Dr Salma Benali » | Une seule colonne ; F5 garde le jour et les filtres | |
| 8 | Cliquer sur le rendez-vous de Nora Fassi | Détail du rendez-vous (T11) ; « ← Espace secrétariat » ramène au même jour, mêmes filtres | |
| 9 | Patient : annuler un rendez-vous (US15) ; secrétariat : « Actualiser » | Le créneau redevient « Libre » (RG09) ; le compteur d'annulations augmente | |
| 10 | Un médecin désactivé (US26) | N'a plus de colonne | |
| 11 | Tablette (768 px) et téléphone (375 px) | Filtres l'un sous l'autre ; la grille défile horizontalement dans son cadre | |
| 12 | Connexion patient, médecin ou administrateur → `/espace-secretariat` | « Accès refusé » | |

Tests automatiques : `backend/tests/test_planning_secretariat.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
