# Recette T11 · Journaliser chaque création, modification et annulation de rendez-vous (BNF13)

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `secretaire@atlas-sante.test` | Espace secrétariat : « Gérer les horaires des médecins », planning du jour (US21, Sprint 3) et, en dessous, « Dernières actions sur les rendez-vous » | |
| 2 | Dans une autre fenêtre, `patient@atlas-sante.test` réserve un créneau (US10) | — | |
| 3 | Secrétariat : « Actualiser » | Nouvelle ligne en tête : date et heure, badge « Création », « Sara Bennani · Dr … », « Réservé pour le … — par Sara Bennani (Patient) » | |
| 4 | « Voir le détail » | Rendez-vous n° … : patient (téléphone, e-mail), médecin et spécialité, date, heure, motif, statut ; « Historique des actions » : la création | |
| 5 | Après US15 : le patient annule ce rendez-vous, puis le secrétariat actualise | Badge « Annulation » ; dans le détail, l'historique montre la création puis l'annulation, dans l'ordre | |
| 6 | Après US16 : le patient déplace un rendez-vous | Badge « Modification » : « Déplacé du … au … » | |
| 7 | Connexion `admin@atlas-sante.test`, ouvrir `/espace-secretariat` | « Accès refusé » : l'administrateur ne lit pas les motifs de consultation | |
| 8 | `/docs` → `GET /secretariat/journal` avec un jeton patient ou médecin | 403 | |
| 9 | Réserver un créneau qui vient d'être pris (recette US11) | Aucune ligne n'apparaît pour la tentative refusée : la trace part avec la transaction annulée | |

La table `journal_audit` existe depuis SC-18 (action, rendez-vous, auteur, date et heure, ancienne et nouvelle
valeur). L'heure enregistrée est celle de la clinique.

Tests automatiques : `backend/tests/test_journal_audit.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
