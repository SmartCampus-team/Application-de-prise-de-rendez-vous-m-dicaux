# Recette US11 · Empêcher toute double réservation simultanée (BNF06)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. Deux navigateurs différents (ou une
fenêtre normale et une fenêtre privée), car chaque fenêtre garde sa propre connexion.

## Deux patients, un seul créneau

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Fenêtre A : connexion `patient@atlas-sante.test` ; fenêtre B : connexion `hamza.idrissi@atlas-sante.test` | Deux patients connectés | |
| 2 | Dans les deux fenêtres : fiche de Dr Salma Benali → même jour → même créneau → Continuer → saisir un motif | Les deux voient le Récapitulatif du même créneau | |
| 3 | Fenêtre A : « Confirmer le rendez-vous » | Rendez-vous réservé | |
| 4 | Fenêtre B : « Confirmer le rendez-vous » | « Ce créneau vient d'être réservé. Choisissez-en un autre. » ; le bouton Confirmer est désactivé | |
| 5 | Fenêtre B : « Voir les créneaux libres de ce jour » | Fiche de Dr Benali sur le même jour ; le créneau pris n'est plus proposé | |
| 6 | Fenêtre B : choisir un autre créneau et réserver | Réservation acceptée | |

## La garantie vient de la base de données

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 7 | Lire `backend/app/models/rendez_vous.py` | Contrainte `UNIQUE (medecin_id, date_heure, actif)` (SC-18), où `actif` vaut NULL pour un rendez-vous annulé | |
| 8 | `pytest tests/test_reservation_concurrente.py -v` | 2 tests réussis : la base départage deux validations simultanées ; 5 patients en parallèle → 1 réservation, 4 réponses 409 | |
| 9 | `pytest tests/test_double_reservation.py -v` (SC-18) | Deux rendez-vous actifs sur le même créneau sont refusés par la base elle-même | |

## Intégration continue

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 10 | Sur GitHub, ouvrir la Pull Request de US11 → onglet *Checks* | Deux contrôles « CI / API (pytest) » et « CI / Site (lint et build) » au vert | |
| 11 | Après la fusion : *Settings → Branches → règle de `main` → Require status checks to pass* → cocher les deux contrôles | Une PR rouge ne peut plus être fusionnée | |

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
