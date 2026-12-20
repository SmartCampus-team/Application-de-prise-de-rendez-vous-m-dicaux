# Recette US23 · Le secrétariat déplace ou annule un rendez-vous (BF17, RG05, RG06, RG09)

Décision du Product Owner (Sprint 3) : le secrétariat change un rendez-vous **jusqu'à son début** ; la règle
des 3 heures (RG08) et le délai de 4 heures (RG07) ne valent que pour le patient en ligne.

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. Sara Bennani a un rendez-vous chez
Dr Leila Chraibi dans environ 2 heures (« Moins de 3 heures » dans son espace).

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `patient@atlas-sante.test` → Mes rendez-vous | Le rendez-vous chez Dr Chraibi n'a ni « Modifier » ni « Annuler » (RG08) | |
| 2 | Connexion `secretaire@atlas-sante.test` → planning → clic sur ce rendez-vous | Détail ; bloc « Changer ce rendez-vous » avec « Déplacer » et « Annuler le rendez-vous » | |
| 3 | « Déplacer » | Créneaux libres de Dr Chraibi, y compris dans moins de 4 heures ; le créneau actuel n'est pas proposé | |
| 4 | Choisir un créneau → « Déplacer le rendez-vous ici » → « Confirmer le nouveau créneau » | « Rendez-vous déplacé au … Prévenez le patient. » ; date et heure à jour ; l'historique se termine par « Modification par Khadija Naciri (Secrétariat) » | |
| 5 | Planning du jour | Le rendez-vous est à sa nouvelle place ; l'ancien créneau est « Libre » | |
| 6 | Deux fenêtres : A déplace sur un créneau, B (patient en ligne ou autre secrétaire) prend ce créneau juste avant la confirmation de A | A : « Ce créneau vient d'être réservé. Choisissez-en un autre. » ; créneaux relus ; le rendez-vous n'a pas bougé | |
| 7 | « Annuler le rendez-vous » → « Oui, annuler » | « Rendez-vous annulé : le créneau est de nouveau libre. » ; statut « Annulé » ; plus de bloc « Changer » ; historique : « Annulation par Khadija Naciri » | |
| 8 | Sara : Mes rendez-vous → Historique | Le rendez-vous est « Annulé » (RG12 : rien n'est supprimé) | |
| 9 | Détail d'un rendez-vous terminé, absent ou annulé | Pas de bloc « Changer ce rendez-vous » | |
| 10 | Déplacer un rendez-vous de Hamza Idrissi sur l'heure d'un autre de ses rendez-vous (chez un autre médecin) | « Hamza Idrissi a déjà un rendez-vous à ce moment-là … (RG06) » | |
| 11 | Mobile (375 px) | Boutons et créneaux utilisables ; fenêtres de confirmation lisibles | |
| 12 | `/docs` : `PATCH /secretariat/rendez-vous/{id}/annulation` avec un jeton patient, médecin ou administrateur | 403 | |

Tests automatiques : `backend/tests/test_changement_secretariat.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
