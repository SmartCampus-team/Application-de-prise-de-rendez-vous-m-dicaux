# Recette US12 · Voir la confirmation à l'écran (RG13)

Prérequis : données fictives neuves, compte `patient@atlas-sante.test` (mot de passe `AtlasSante2026!`).

## Confirmation de la réservation

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Réserver un créneau (recette US10, étapes 1 à 6) | Page « Réservation confirmée » : médecin et spécialité, date, heure de début et de fin, motif, statut « À venir », adresse et téléphone de la clinique | |
| 2 | Appuyer sur F5 | La même confirmation s'affiche (les données sont relues dans l'API) | |
| 3 | « Retour à l'accueil » | Page d'accueil | |
| 4 | Revenir en arrière, puis « Voir mes rendez-vous » | Page Mes rendez-vous (son contenu arrive avec US13) | |
| 5 | Le bouton Retour du navigateur depuis la confirmation | Ne ramène pas sur le Récapitulatif (pas de double envoi) | |
| 6 | Se connecter avec `hamza.idrissi@atlas-sante.test` et ouvrir l'adresse de la confirmation de Sara (`/mes-rendez-vous/<numéro>/confirmation`) | « Rendez-vous introuvable » : un patient ne voit pas les rendez-vous d'un autre | |

## Confirmation après une annulation et une modification (à vérifier après US15 et US16)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 7 | Mes rendez-vous → Annuler → confirmer (US15) | Page « Rendez-vous annulé » : même récapitulatif, statut « Annulé », « Le créneau est libéré… » | |
| 8 | Mes rendez-vous → Modifier → nouveau créneau (US16) | Page « Rendez-vous modifié » : ancien créneau barré, nouvelle date et nouvelle heure | |

Les coordonnées de la clinique viennent de `backend/.env` (`CLINIQUE_NOM`, `CLINIQUE_ADRESSE`, `CLINIQUE_TELEPHONE`) ;
les valeurs par défaut sont fictives.

Tests automatiques : `backend/tests/test_confirmation.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
