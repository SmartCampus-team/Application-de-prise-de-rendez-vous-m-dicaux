# Recette US03 · Se déconnecter

Prérequis : données fictives chargées, mot de passe `AtlasSante2026!`.

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Se connecter avec chacun des 4 comptes de test | Le bouton « Déconnexion » est visible dans l'en-tête, sur toutes les pages | |
| 2 | Cliquer sur « Déconnexion » | Retour à la page Connexion ; le bouton « Se connecter » réapparaît | |
| 3 | Outils du navigateur → Application → Local Storage | La clé `atlas-sante.session` a disparu (jeton supprimé) | |
| 4 | Patient : ouvrir « Mes rendez-vous », se déconnecter, puis bouton **Retour** du navigateur | Redirection vers la connexion, la page protégée ne s'affiche pas | |
| 5 | Médecin : ouvrir `/espace-medecin`, se déconnecter, puis **Retour** deux fois | Toujours la connexion | |
| 6 | Après le cas 4, se reconnecter avec le même compte | Retour sur « Mes rendez-vous » (page demandée) | |
| 7 | Ouvrir le site dans deux onglets, se déconnecter dans le premier, revenir sur le second | Le second onglet est aussi déconnecté | |
| 8 | Sur mobile (375 px) : ouvrir le menu | Prénom, initiales et « Déconnexion » visibles dans le menu | |

La protection du cas 4 vient du composant `RouteProtegee` (US04) : sans session, toute page
protégée renvoie vers `/connexion?retour=…`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
