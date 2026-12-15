# Recette US10 · Réserver un créneau libre avec un motif

Prérequis : données fictives neuves (`python -m scripts.donnees_fictives --reinitialiser`), mot de passe `AtlasSante2026!`.
Choisir un jour ouvré au moins un jour après aujourd'hui (les créneaux à moins de 4 heures ne sont pas proposés).

## Parcours complet (BNF08 : 5 étapes au plus)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Déconnecté, accueil → carte « Dr Salma Benali » (étape 1) | Fiche du médecin et ses créneaux | |
| 2 | Choisir un mardi (étape 2), puis 09:00 (étape 3), puis « Continuer » (étape 4) | Page Connexion avec « Connectez-vous, ou créez votre compte, pour réserver le créneau choisi. » | |
| 3 | Se connecter avec `patient@atlas-sante.test` | Retour sur le **Récapitulatif** du créneau choisi : Dr Salma Benali, Cardiologie, mardi, 09:00 – 09:30 (30 minutes), Clinique Atlas | |
| 4 | « Confirmer le rendez-vous » sans motif | « Indiquez le motif de la consultation. » sous le champ | |
| 5 | Coller un texte de plus de 200 caractères | La saisie s'arrête à 200 ; le compteur affiche « 200 / 200 caractères » | |
| 6 | Motif « Contrôle annuel » → « Confirmer le rendez-vous » (étape 5) | Page « Réservation confirmée » (US12) : Dr Salma Benali, mardi, 09:00 – 09:30, motif, adresse de la clinique | |
| 7 | Compter les clics de l'accueil à la confirmation | 5 au plus : carte du médecin, jour, créneau, Continuer, Confirmer (le jour est déjà choisi s'il a des créneaux) | |

## Règles

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 8 | Revenir sur la fiche de Dr Benali, même mardi | 09:00 n'est plus proposé ; 09:30 l'est (RG05) | |
| 9 | Réserver un autre jour chez Dr Benali | « Vous avez déjà un rendez-vous à venir avec Dr Salma Benali, le mardi … à 09:00. Modifiez-le ou annulez-le… » (RG06) | |
| 10 | Réserver le même mardi à 09:00 chez Dr Mehdi Ouazzani | « Vous avez déjà un rendez-vous à ce moment-là : Dr Salma Benali, le mardi … à 09:00 (RG06). » | |
| 11 | Variante « Créer un compte » : déconnecté, choisir un créneau → Continuer → « Créer un compte » → inscription | Après l'inscription, retour sur le Récapitulatif du créneau | |
| 12 | Connecté en médecin, ouvrir une fiche et choisir un créneau | « Continuer » est désactivé : « La réservation en ligne se fait avec un compte patient. » | |
| 13 | `http://localhost:8000/docs` → Authorize avec un jeton patient → `POST /rendez-vous` sur un créneau dans moins de 4 heures | 422 « La réservation en ligne se fait au moins 4 heures à l'avance (RG07)… » | |
| 14 | Même chose au-delà de 2 mois | 422 « La réservation en ligne est ouverte 2 mois à l'avance… » | |

L'auteur et la date de création (BNF13) sont vérifiés par `test_reserver_un_creneau_libre` ; le journal d'audit les affiche à partir de T11.

Tests automatiques : `backend/tests/test_reservation.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
