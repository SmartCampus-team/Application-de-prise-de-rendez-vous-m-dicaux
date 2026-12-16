# Recette US15 · Annuler un rendez-vous (BF10, RG08, RG09, RG12, BNF13)

Prérequis : données fictives rechargées juste avant (`--reinitialiser`), mot de passe `AtlasSante2026!`.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | `patient@atlas-sante.test` réserve chez Dr Salma Benali dans 2 jours (US10), puis Mes rendez-vous | La carte du rendez-vous a un bouton « Annuler » | |
| 2 | « Annuler » | Fenêtre « Annuler ce rendez-vous ? » avec le médecin, la date et l'heure ; « Garder le rendez-vous » et « Oui, annuler le rendez-vous » | |
| 3 | « Garder le rendez-vous » (ou touche Échap) | La fenêtre se ferme, rien ne change | |
| 4 | « Annuler » → « Oui, annuler le rendez-vous » | Page « Rendez-vous annulé » (RG13) : même récapitulatif, statut « Annulé » | |
| 5 | « Voir mes rendez-vous » | Le rendez-vous n'est plus dans « À venir » ; il est dans « Historique » avec le statut « Annulé » (RG12) | |
| 6 | Fiche de Dr Benali, même jour | Le créneau est de nouveau proposé (RG09) ; un autre patient peut le réserver | |
| 7 | Secrétariat → Dernières actions | « Annulation » par Sara Bennani (Patient), à l'heure de l'annulation (BNF13) | |
| 8 | Rendez-vous avec Dr Leila Chraibi, dans moins de 3 heures (données de US14) | Pas de bouton Annuler ; message « Moins de 3 heures avant le rendez-vous… appelez le secrétariat » (RG08) | |
| 9 | `/docs` → `PATCH /rendez-vous/{id}/annulation` sur ce rendez-vous, avec le jeton de Sara | 409 « Moins de 3 heures avant le rendez-vous, il ne peut plus être annulé en ligne (RG08)… » | |
| 10 | Même appel avec le jeton de `hamza.idrissi@atlas-sante.test` sur un rendez-vous de Sara | 404 « Rendez-vous introuvable. » | |

L'annulation à 3 h 01 (acceptée) et à 2 h 59 (refusée) est vérifiée par `test_rg08_annulation_possible_a_3h01_refusee_a_2h59`,
avec l'heure de la clinique figée.

Tests automatiques : `backend/tests/test_annulation.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
