# Recette US09 · Consulter les créneaux libres d'un médecin jour par jour

Règles vérifiées : RG04 (durée de créneau propre au médecin), RG05 (créneau réservé masqué), RG07
(ni passé, ni à moins de 4 heures, ni au-delà de **2 mois**, horizon retenu par l'équipe).

Prérequis : données fictives chargées. Dr Salma Benali consulte du lundi au vendredi,
09:00–12:00 et 14:00–17:00, créneaux de 30 minutes.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Accueil → carte de Dr Salma Benali | Profil à gauche, sélecteur de jour et créneaux à droite (ordinateur) | |
| 2 | Choisir un mardi | 12 créneaux : 09:00 à 11:30 puis 14:00 à 16:30 | |
| 3 | Dr Mehdi Ouazzani (créneaux de 45 min), même mardi | 09:00, 09:45, 10:30, 11:15, 14:00… (RG04) | |
| 4 | Choisir un samedi ou un dimanche | Jour grisé dans le sélecteur ; s'il est choisi : « Aucun créneau libre » et bouton « Prochain jour disponible » | |
| 5 | Cliquer sur « Prochain jour disponible » | Le jour proposé est sélectionné et ses créneaux s'affichent | |
| 6 | Aujourd'hui, en semaine | Aucun créneau passé ni dans les 4 prochaines heures | |
| 7 | Faire défiler le sélecteur jusqu'au bout | Dernier jour = aujourd'hui + 2 mois | |
| 8 | Cliquer sur un créneau | Il passe en vert foncé ; « Créneau choisi : … à … » s'affiche | |
| 9 | Changer de jour | Le créneau choisi est oublié | |
| 10 | Mobile (375 px) | Profil puis créneaux l'un sous l'autre ; créneaux sur 3 colonnes | |
| 11 | `/medecins/999` | « Médecin introuvable » et lien vers la liste | |

Une fois US10 (Sprint 2) livrée : réserver un créneau, puis vérifier qu'il disparaît des
disponibilités (RG05).

Tests automatiques : `test_creneaux_service.py` (RG04, RG05, RG07, périodes bloquées),
`test_creneaux_bornes.py` (4 heures, 2 mois, jour sans horaire), `test_creneaux_api.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
