# Recette US08 · Définir les horaires de consultation et la durée d'un créneau

Prérequis : données fictives chargées, mot de passe `AtlasSante2026!`.

## Avec le compte médecin (`salma.benali@atlas-sante.test`)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Se connecter → « Gérer mes horaires » | Page « Mes horaires de consultation », lundi à vendredi 09:00–12:00 et 14:00–17:00 | |
| 2 | Pas de liste « Médecin » | Le médecin ne voit que ses propres horaires | |
| 3 | Samedi → « + Ajouter » → Enregistrer | « Horaires enregistrés… » ; la fiche publique montre le samedi ouvert (US09) | |
| 4 | Lundi : mettre la 1ʳᵉ plage en 09:00–15:00 | « Deux plages se chevauchent. », bouton Enregistrer désactivé | |
| 5 | Mettre une fin avant le début | « La fin de chaque plage doit être après son début. » | |
| 6 | Durée 20 minutes → Enregistrer | Créneaux de 20 min sur la fiche publique (RG04) | |
| 7 | Supprimer toutes les plages d'un jour | Le jour affiche « Fermé » | |
| 8 | Dans `/docs`, `PUT /medecins/{id}/horaires` sur un AUTRE médecin avec ce jeton | 403 | |

## Avec le compte secrétaire (`secretaire@atlas-sante.test`)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 9 | Se connecter → « Gérer les horaires des médecins » | Page « Horaires des médecins » avec une liste des 8 médecins | |
| 10 | Choisir Dr Nadia Tazi, modifier, enregistrer | Enregistré ; en revenant sur Dr Tazi, les changements sont là | |
| 11 | Changer de médecin sans enregistrer | Le formulaire affiche les horaires du nouveau médecin | |

## Règles

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 12 | Patient ou administrateur : ouvrir `/horaires` | « Accès refusé » | |
| 13 | Supprimer tous les horaires d'un médecin | Il apparaît « Pas de créneau en ligne » dans la liste (RG03) | |
| 14 | Un rendez-vous existe (créé en base ou après US10), changer les horaires | Le rendez-vous est toujours là | |

Tests automatiques : `backend/tests/test_horaires.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
