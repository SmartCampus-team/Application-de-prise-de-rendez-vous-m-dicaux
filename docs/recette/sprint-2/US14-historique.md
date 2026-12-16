# Recette US14 · Consulter l'historique de mes rendez-vous (BF11, RG11, RG12)

Prérequis : données fictives **rechargées juste avant la recette** (`python -m scripts.donnees_fictives --reinitialiser`) :
elles datent les rendez-vous de Sara Bennani à partir de l'heure du chargement (un jour de week-end est ramené
au vendredi précédent). Mot de passe `AtlasSante2026!`.

| Rendez-vous chargé | Médecin | Statut en base |
|---|---|---|
| il y a 45 jours, 10:00 | Dr Leila Chraibi | Terminé |
| il y a 20 jours, 15:00 | Dr Youssef El Amrani | Absent |
| il y a 10 jours, 09:30 | Dr Hind Lahlou | Annulé |
| hier (ou vendredi), 11:00 | Dr Karim Alaoui | **À venir** (passé, pas encore clos) |
| dans environ 2 heures | Dr Leila Chraibi | À venir |

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `patient@atlas-sante.test` → Mes rendez-vous → « Historique » | 4 rendez-vous, du plus récent au plus ancien : Dr Karim Alaoui (hier), Dr Hind Lahlou, Dr Youssef El Amrani, Dr Leila Chraibi | |
| 2 | Lire la carte de Dr Karim Alaoui | Statut « Terminé » : passé automatiquement de « À venir » à « Terminé » (RG11) | |
| 3 | Lire la carte de Dr Youssef El Amrani | Statut « Absent » : il n'est pas remplacé par « Terminé » (RG11) | |
| 4 | Lire la carte de Dr Hind Lahlou | Statut « Annulé » : un rendez-vous annulé reste dans l'historique (RG12) | |
| 5 | Onglet « À venir » | Seulement Dr Leila Chraibi (dans environ 2 heures), avec le message des 3 heures (RG08) | |
| 6 | Copier l'adresse de l'onglet Historique (`/mes-rendez-vous?onglet=historique`), la rouvrir | L'onglet Historique est sélectionné | |
| 7 | Connexion `hamza.idrissi@atlas-sante.test` → Historique | « Aucun rendez-vous passé ou annulé pour l'instant. » : on ne voit que ses propres rendez-vous | |
| 8 | `/docs` | Aucune route `DELETE` sur les rendez-vous (RG12) | |

Tests automatiques : `backend/tests/test_historique.py` et `test_donnees_fictives.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
