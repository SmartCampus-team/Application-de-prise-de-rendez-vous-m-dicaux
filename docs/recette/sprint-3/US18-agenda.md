# Recette US18 · Consulter mon agenda de médecin (BF14, BNF05, RG11)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. L'agenda de Dr Salma Benali contient,
l'après-midi : un rendez-vous terminé le dernier jour ouvré (Rachid Bennis, 14:00), et deux rendez-vous à venir,
le prochain mercredi à 15:00 (Nora Fassi) et le prochain jeudi à 16:00 (Rachid Bennis).

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `salma.benali@atlas-sante.test` | Redirection vers « Mon agenda » (`/espace-medecin`), vue Semaine, colonne d'aujourd'hui mise en avant | |
| 2 | Lire la semaine | Lundi au vendredi : créneaux de 30 min de 09:00 à 16:30 ; samedi et dimanche : « Pas de consultation » ; résumé « N rendez-vous · N créneaux libres à venir » | |
| 3 | « Semaine suivante » jusqu'à voir le mercredi des données | Case de Nora Fassi à 15:00 : nom, « 15:00 – 15:30 · À venir », motif « Palpitations depuis une semaine » ; l'adresse contient `?date=` | |
| 4 | F5 puis bouton Retour du navigateur | F5 garde la même semaine ; Retour ramène à la semaine précédente | |
| 5 | Cliquer sur l'en-tête du jeudi | Vue Jour (`?vue=jour&date=…`) : liste des créneaux, Rachid Bennis à 16:00 avec son motif | |
| 6 | « Aujourd'hui » puis « Jour précédent » jusqu'au dernier jour ouvré | Rachid Bennis à 14:00, statut « Terminé » (RG11) ; créneaux passés pâlis | |
| 7 | Déconnexion, connexion `nadia.tazi@atlas-sante.test` → Mon agenda, même semaine | Aucun rendez-vous de Dr Benali, ni nom de patient ni motif (BNF05) | |
| 8 | Connexion `patient@atlas-sante.test`, `secretaire@…` ou `admin@…` → `/espace-medecin` | « Accès refusé » | |
| 9 | Patient : réserver un créneau libre de Dr Benali (US10), puis reconnexion Dr Benali | Le nouveau rendez-vous apparaît dans l'agenda ; s'il est annulé (US15), son créneau redevient « Libre » (RG09) | |
| 10 | Tablette (768 px) puis téléphone (375 px) | Vue Jour par défaut ; la vue Semaine défile horizontalement sans déborder de la page | |
| 11 | « Gérer mes horaires » | Page des horaires (US08) | |

Les périodes bloquées (congés, réunion, formation, garde) s'affichent grisées et hachurées avec leur motif ; aucune
n'est dans les données fictives tant que US19 « Bloquer une période » est au backlog. Elles sont vérifiées par
`test_les_periodes_bloquees_sont_grisees`.

Tests automatiques : `backend/tests/test_agenda_medecin.py`, `backend/tests/test_donnees_fictives.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
