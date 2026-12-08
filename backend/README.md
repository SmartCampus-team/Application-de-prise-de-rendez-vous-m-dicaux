# API Atlas Santé (FastAPI)

API REST du site Atlas Santé, structurée en couches (BNF12) et documentée automatiquement.

## Lancer l'API

Depuis le dossier `backend/` :

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # Windows : copy .env.example .env
alembic upgrade head
python -m scripts.donnees_fictives
uvicorn app.main:app --reload
```

| Adresse | Contenu |
|---|---|
| <http://localhost:8000/docs> | Documentation interactive (Swagger UI) : chaque membre peut y tester les routes |
| <http://localhost:8000/redoc> | Documentation en lecture (ReDoc) |
| <http://localhost:8000/sante> | État de l'API et de la base de données |

Pour que les autres membres de l'équipe atteignent `/docs` depuis leur poste sur le même réseau :
`uvicorn app.main:app --reload --host 0.0.0.0`, puis `http://<adresse-ip-du-poste>:8000/docs`.

## Architecture en couches

```
app/
├── main.py          création de l'application, CORS, enregistrement des routes
├── core/            configuration (.env), connexion à la base
├── routers/         couche présentation : routes HTTP, sans règle métier
├── services/        couche métier : règles de gestion RG01…RG13 (testées en premier, TDD)
├── repositories/    couche d'accès aux données : requêtes SQLAlchemy
├── models/          tables SQLAlchemy
└── schemas/         schémas Pydantic des entrées et sorties
```

Une requête traverse toujours les couches dans le même ordre :
`router → service → repository → base`. Exemple avec `GET /sante` :
`routers/sante.py` → `services/sante_service.py` → `repositories/sante_repository.py`.

Pour ajouter une fonctionnalité : un schéma dans `schemas/`, un repository, un service (avec
ses tests écrits avant le code), puis la route dans `routers/`, enregistrée dans `main.py`.

## Base de données et migrations

| Environnement | Base | Configuration |
|---|---|---|
| Local | SQLite, fichier `backend/atlas_sante.db` | aucune : valeur par défaut |
| Démonstration | MySQL 8 | `DATABASE_URL=mysql+pymysql://…` dans `.env` |
| Tests | SQLite en mémoire | automatique (`tests/conftest.py`) |

Les migrations sont gérées par Alembic, toujours depuis le dossier `backend/` :

```bash
alembic upgrade head                            # appliquer toutes les migrations
alembic revision --autogenerate -m "message"    # créer une migration après avoir modifié un modèle
alembic downgrade -1                            # annuler la dernière migration
```

Toujours relire une migration générée avant de la committer.

### Préparer MySQL pour la démonstration

```sql
CREATE DATABASE atlas_sante CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'atlas'@'%' IDENTIFIED BY 'motdepasse';
GRANT ALL PRIVILEGES ON atlas_sante.* TO 'atlas'@'%';
```

Puis, dans `.env` : `DATABASE_URL=mysql+pymysql://atlas:motdepasse@localhost:3306/atlas_sante?charset=utf8mb4`
et `alembic upgrade head`.

### Modèle de données

Les 10 tables, le MCD, le MLD et les règles de gestion portées par la base sont décrits dans
[docs/base-de-donnees/mcd-mld.md](../docs/base-de-donnees/mcd-mld.md). La règle centrale :
un créneau n'appartient qu'à un seul rendez-vous actif, garanti par la contrainte
`uq_rendez_vous_creneau_actif` de la table `rendez_vous`.

### Données fictives

Après `alembic upgrade head` :

```bash
python -m scripts.donnees_fictives                  # ne fait rien si la base contient déjà des données
python -m scripts.donnees_fictives --reinitialiser  # vide les tables puis recharge tout
```

Le script crée 6 spécialités, 8 médecins avec leurs horaires, 3 patients, une secrétaire et
un administrateur. Tous les comptes ont le mot de passe `AtlasSante2026!`.

| Rôle | Compte de test |
|---|---|
| Patient | `patient@atlas-sante.test` |
| Médecin | `salma.benali@atlas-sante.test` |
| Secrétaire | `secretaire@atlas-sante.test` |
| Administrateur | `admin@atlas-sante.test` |

Ces comptes ne servent qu'au développement et à la démonstration : ne jamais les créer sur
une base qui contient de vraies données de patients.

## Variables d'environnement

| Variable | Rôle | Valeur par défaut |
|---|---|---|
| `ENVIRONNEMENT` | `local`, `test` ou `demo` | `local` |
| `DATABASE_URL` | adresse SQLAlchemy de la base | SQLite `backend/atlas_sante.db` |
| `CORS_ORIGINES` | adresses du site autorisées, séparées par des virgules | `http://localhost:5173` |

Le fichier `.env` n'est jamais versionné ; `.env.example` sert de modèle.

## Tests

```bash
pytest
```
