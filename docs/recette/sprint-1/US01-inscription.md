# Recette US01 · Créer un compte patient

## Tests Postman (API)

1. Lancer l'API : `uvicorn app.main:app --reload` dans `backend/`.
2. Dans Postman : *Import* → `docs/postman/US01-inscription.postman_collection.json`.
3. *Run collection* : les 5 requêtes s'enchaînent ; chacune vérifie sa réponse (onglet *Test Results*).

| # | Requête | Attendu |
|---|---|---|
| 1 | Inscription réussie | 201, jeton, rôle patient, e-mail en minuscules |
| 2 | Même adresse | 409 « Un compte existe déjà avec cette adresse e-mail. » (RG01) |
| 3 | Mot de passe de 7 caractères | 422 sur `mot_de_passe` |
| 4 | Consentement non coché | 422 sur `consentement` (BNF04) |
| 5 | Connexion avec le nouveau compte | 200 |

## Parcours d'inscription (site)

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion → lien « Créer un compte » | Page « Créer un compte » | |
| 2 | Envoyer le formulaire vide | Un message sous chaque champ et sous la case | |
| 3 | Mots de passe différents | « Les deux mots de passe ne sont pas identiques. » | |
| 4 | Téléphone `12345` | « Numéro invalide (exemple : 06 12 34 56 78). » | |
| 5 | Lien « En savoir plus sur mes données » | Page Données personnelles dans un nouvel onglet | |
| 6 | Formulaire correct, case cochée | Compte créé, arrivée connecté sur l'accueil | |
| 7 | Recommencer avec la même adresse | « Un compte existe déjà avec cette adresse e-mail. » | |
| 8 | Se déconnecter puis se reconnecter avec le nouveau compte | Connexion réussie | |
| 9 | Vérifier en base (`sqlite3 atlas_sante.db "select mot_de_passe_hash from utilisateur order by id desc limit 1"`) | Empreinte `$2b$…`, jamais le mot de passe (BNF01) | |
| 10 | Refaire 2 à 6 sur mobile (375 px) | Prénom et nom l'un sous l'autre, formulaire lisible | |

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
