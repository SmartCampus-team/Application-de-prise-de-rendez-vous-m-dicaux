# Flux Git de l'équipe

Ce flux s'applique à tous les tickets Jira du projet **SC**. Il garantit trois choses demandées
par la Definition of Done : tout le code est sur Git, rien n'arrive dans `main` sans relecture,
et chaque branche, commit et pull request apparaît dans le ticket Jira correspondant.

## Règles

1. `main` est protégée : on n'y pousse jamais directement, on y fusionne par pull request.
2. Une branche par ticket : `feature/SC-n-mots-cles` (minuscules, mots séparés par des tirets, sans accents).
3. Chaque message de commit commence par la clé du ticket : `SC-n Verbe à l'indicatif…`.
4. Une pull request doit être relue et approuvée par **une autre personne** que son auteur.
5. Au plus **2 tickets « En cours »** par personne dans Jira.

## Cycle d'un ticket

| Étape | Dans Jira | Dans Git / GitHub |
|---|---|---|
| 1. Je prends le ticket | Je m'assigne le ticket et le passe en **En cours** | `git switch main` puis `git pull` |
| 2. Je crée ma branche | — | `git switch -c feature/SC-n-mots-cles` |
| 3. Je code | Je coche les sous-tâches terminées | `git add …` puis `git commit -m "SC-n …"` (petits commits) |
| 4. Je pousse | — | `git push -u origin feature/SC-n-mots-cles` |
| 5. J'ouvre la pull request | Je passe le ticket en **En revue** | PR vers `main`, titre `SC-n …`, modèle rempli, un relecteur demandé |
| 6. Relecture | — | Le relecteur commente puis approuve (« Approve ») |
| 7. Fusion | Je passe le ticket en **Terminé** si la Definition of Done est remplie | « Create a merge commit », puis suppression de la branche |

### Exemple complet

```bash
git switch main
git pull
git switch -c feature/SC-11-front-react
# … modifications …
git add frontend/
git commit -m "SC-11 Crée le gabarit de page : en-tête, navigation, pied de page"
git push -u origin feature/SC-11-front-react
```

### Mettre sa branche à jour avec `main`

Quand `main` a avancé pendant que vous travailliez :

```bash
git fetch origin
git merge origin/main      # résoudre les conflits éventuels, puis commit
git push
```

On utilise `merge` plutôt que `rebase` : l'historique reste simple à comprendre et on ne réécrit
jamais une branche déjà poussée.

### Ticket qui dépend d'un autre ticket

Si votre ticket a besoin du code d'une branche pas encore fusionnée (par exemple SC-18 a besoin
de la structure de l'API livrée par SC-13), créez votre branche à partir de la sienne :

```bash
git fetch origin
git switch -c feature/SC-18-modele-bdd origin/feature/SC-13-api-fastapi-couches
```

Ouvrez votre pull request vers `main` une fois la branche dont vous dépendez fusionnée : elle ne
montrera alors plus que vos propres commits. C'est pour cela que l'équipe fusionne avec
« Create a merge commit » et non « Squash and merge ».

## Relire une pull request

- La PR cite le bon ticket et son titre commence par `SC-n`.
- Le code fait ce que disent les critères d'acceptation du ticket, ni plus ni moins.
- Les tests passent en local (`pytest` dans `backend/`, `npm run build` et `npm run lint` dans `frontend/`).
- Pas de secret, de mot de passe réel ni de fichier `.env` dans le diff.
- Les commentaires de relecture sont précis et bienveillants ; l'auteur répond à chacun.

## Protéger la branche `main` (à faire une fois, par l'administrateur du dépôt)

**Avec le script** (nécessite [GitHub CLI](https://cli.github.com/) connecté par `gh auth login`) :

```bash
bash scripts/github/proteger-main.sh <organisation>/atlas-sante
```

**À la main**, dans GitHub : *Settings → Branches → Add classic branch protection rule* :

- Branch name pattern : `main`
- Cocher *Require a pull request before merging*, puis *Require approvals* = 1
- Cocher *Dismiss stale pull request approvals when new commits are pushed*
- Cocher *Do not allow bypassing the above settings*
- Laisser décochés *Allow force pushes* et *Allow deletions*

La protection de branche est gratuite sur un dépôt public ; sur un dépôt privé, elle demande un
compte GitHub Pro, Team ou Education (GitHub Student Developer Pack).

Intégration continue (depuis US11) : à chaque pull request, GitHub Actions lance les tests de l'API,
la migration, le lint et le build du site (`.github/workflows/ci.yml`). Une fois le premier passage
terminé, les ajouter à la règle : cocher *Require status checks to pass before merging*, puis choisir
« API (pytest) » et « Site (lint et build) ». Une PR dont un contrôle est rouge ne peut plus être fusionnée.
