# Modèle de données d'Atlas Santé

Ticket : **SC-18 · Modéliser la base de données** (Sprint 0).

Un modèle unique d'où découlent toutes les règles de gestion, dont la règle centrale :
**un créneau n'appartient qu'à un seul rendez-vous actif** (RG05, BNF06).

## 1. MCD (modèle conceptuel)

Entités et associations, avec leurs cardinalités (min, max) :

| Association | Entité A | Card. A | Entité B | Card. B | Lecture |
|---|---|---|---|---|---|
| Possède | Rôle | 0,n | Utilisateur | 1,1 | Un utilisateur a un seul rôle |
| Est | Utilisateur | 0,1 | Patient | 1,1 | Un patient est un utilisateur |
| Est | Utilisateur | 0,1 | Médecin | 1,1 | Un médecin est un utilisateur |
| Exerce | Médecin | 1,n | Spécialité | 0,n | Un médecin a au moins une spécialité (RG03) |
| Consulte selon | Médecin | 0,n | Horaire | 1,1 | Plages hebdomadaires de consultation (BF15) |
| Bloque | Médecin | 0,n | Indisponibilité | 1,1 | Congés, réunions, formations, gardes (BF16) |
| Réserve | Patient | 0,n | Rendez-vous | 1,1 | |
| Reçoit | Médecin | 0,n | Rendez-vous | 1,1 | |
| Crée | Utilisateur | 0,n | Rendez-vous | 1,1 | Le patient ou la secrétaire (BNF13) |
| Trace | Rendez-vous | 0,n | Journal d'audit | 1,1 | Création, modification, annulation (BNF13) |
| Agit | Utilisateur | 0,n | Journal d'audit | 1,1 | Auteur de l'action |

```mermaid
erDiagram
    ROLE ||--o{ UTILISATEUR : possede
    UTILISATEUR ||--o| PATIENT : est
    UTILISATEUR ||--o| MEDECIN : est
    MEDECIN }o--o{ SPECIALITE : exerce
    MEDECIN ||--o{ HORAIRE : "consulte selon"
    MEDECIN ||--o{ INDISPONIBILITE : bloque
    PATIENT ||--o{ RENDEZ_VOUS : reserve
    MEDECIN ||--o{ RENDEZ_VOUS : recoit
    UTILISATEUR ||--o{ RENDEZ_VOUS : cree
    RENDEZ_VOUS ||--o{ JOURNAL_AUDIT : trace
    UTILISATEUR ||--o{ JOURNAL_AUDIT : agit

    ROLE {
        int id PK
        string code UK "patient, medecin, secretaire, admin"
        string libelle
    }
    UTILISATEUR {
        int id PK
        string email UK
        string mot_de_passe_hash
        string nom
        string prenom
        string telephone
        int role_id FK
        bool actif
    }
    PATIENT {
        int id PK
        int utilisateur_id FK, UK
        datetime consentement_donnees_le
    }
    MEDECIN {
        int id PK
        int utilisateur_id FK, UK
        text presentation
        string photo_url
        int duree_creneau_minutes "30 par défaut"
    }
    SPECIALITE {
        int id PK
        string nom UK
        string slug UK
        bool active
    }
    HORAIRE {
        int id PK
        int medecin_id FK
        int jour_semaine "0 lundi ... 6 dimanche"
        time heure_debut
        time heure_fin
    }
    INDISPONIBILITE {
        int id PK
        int medecin_id FK
        datetime debut
        datetime fin
        string motif "conges, reunion, formation, garde"
    }
    RENDEZ_VOUS {
        int id PK
        int patient_id FK
        int medecin_id FK
        datetime date_heure
        int duree_minutes
        string motif "200 caractères max"
        string statut "a_venir, termine, annule, absent"
        bool actif "1, ou NULL si annulé"
        int cree_par_id FK
    }
    JOURNAL_AUDIT {
        int id PK
        string action "creation, modification, annulation"
        int rendez_vous_id FK
        int auteur_id FK
        datetime date_heure
        json ancienne_valeur
        json nouvelle_valeur
    }
```

GitHub affiche ce diagramme directement dans la page. Pour l'exporter en image (livrable) :
<https://mermaid.live>, coller le bloc puis *Actions → PNG*.

## 2. MLD (modèle logique)

Clé primaire notée `PK`, clés étrangères précédées de `#`.

- **role** (`PK` id, code, libelle)
- **utilisateur** (`PK` id, email, mot_de_passe_hash, nom, prenom, telephone, #role_id, actif, cree_le, modifie_le)
- **patient** (`PK` id, #utilisateur_id, consentement_donnees_le)
- **medecin** (`PK` id, #utilisateur_id, presentation, photo_url, duree_creneau_minutes)
- **specialite** (`PK` id, nom, slug, active)
- **medecin_specialite** (`PK` (#medecin_id, #specialite_id))
- **horaire** (`PK` id, #medecin_id, jour_semaine, heure_debut, heure_fin)
- **indisponibilite** (`PK` id, #medecin_id, debut, fin, motif, commentaire, cree_le, modifie_le)
- **rendez_vous** (`PK` id, #patient_id, #medecin_id, date_heure, duree_minutes, motif, statut, actif, #cree_par_id, cree_le, modifie_le)
- **journal_audit** (`PK` id, action, #rendez_vous_id, #auteur_id, date_heure, ancienne_valeur, nouvelle_valeur)

Choix de modélisation :

- Une seule table `utilisateur` pour la connexion des 4 rôles ; `patient` et `medecin` portent
  ce qui leur est propre (relation 1–0,1). La secrétaire et l'administrateur n'ont besoin
  d'aucune donnée en plus.
- `medecin_specialite` réalise l'association plusieurs-à-plusieurs Médecin–Spécialité.
- `rendez_vous.duree_minutes` copie la durée de créneau du médecin au moment de la réservation :
  si le médecin change sa durée plus tard, les rendez-vous déjà pris ne bougent pas.
- Les statuts et motifs sont stockés en texte avec une contrainte `CHECK` : le schéma est
  identique sous SQLite (local) et MySQL (démo).

## 3. Règles de gestion portées par la base

| Règle | Comment la base la garantit |
|---|---|
| RG01 · Une adresse e-mail = un seul compte | `UNIQUE (utilisateur.email)` |
| RG04 · Durée de créneau propre au médecin, 30 min par défaut | `medecin.duree_creneau_minutes DEFAULT 30`, `CHECK (> 0)` |
| RG05 / BNF06 · Pas de double réservation | `UNIQUE (medecin_id, date_heure, actif)` sur `rendez_vous`, voir §4 |
| RG12 · Aucun rendez-vous supprimé | Annulation = statut `annule` ; clés étrangères `ON DELETE RESTRICT` vers `rendez_vous` |
| BNF01 · Mots de passe jamais en clair | Colonne `mot_de_passe_hash` (bcrypt) |
| BNF04 · Consentement (loi 09-08) | `patient.consentement_donnees_le` |
| BNF13 · Traçabilité | `rendez_vous.cree_par_id`, table `journal_audit` |
| Horaires cohérents (BF15) | `CHECK (heure_debut < heure_fin)`, `CHECK (jour_semaine BETWEEN 0 AND 6)` |
| Périodes bloquées cohérentes (BF16) | `CHECK (debut < fin)` |

Les règles qui dépendent de l'heure courante (RG07 : délai minimal et horizon de réservation ;
RG08 : modification ou annulation jusqu'à 3 heures avant) sont vérifiées dans la couche
`services` de l'API, pas dans la base.

## 4. La contrainte anti-double réservation

Deux patients qui valident le même créneau au même instant passent tous les deux les
vérifications du code ; seule la base peut trancher. La table `rendez_vous` contient donc :

- une colonne `actif` qui vaut `1` tant que le rendez-vous n'est pas annulé, et `NULL` une fois annulé ;
- la contrainte `uq_rendez_vous_creneau_actif UNIQUE (medecin_id, date_heure, actif)`.

En SQL, deux `NULL` ne sont jamais égaux : plusieurs rendez-vous **annulés** peuvent donc
partager un créneau, mais deux rendez-vous **actifs** ne le peuvent pas. La seconde
insertion échoue avec une erreur d'intégrité, que l'API traduira en réponse 409.

La contrainte `CHECK ck_rendez_vous_actif_selon_statut` empêche qu'un rendez-vous annulé reste
actif, et le modèle SQLAlchemy met `actif` à jour automatiquement quand le statut change.

Exemple :

| id | medecin_id | date_heure | statut | actif | |
|---|---|---|---|---|---|
| 1 | 4 | 2026-12-02 10:30 | annule | NULL | annulé : libère le créneau |
| 2 | 4 | 2026-12-02 10:30 | a_venir | 1 | accepté |
| 3 | 4 | 2026-12-02 10:30 | a_venir | 1 | **refusé** : doublon de la ligne 2 |

Tests : `backend/tests/test_double_reservation.py`.

## 5. Données fictives

`python -m scripts.donnees_fictives` (dossier `backend/`) crée 4 rôles, 6 spécialités,
8 médecins avec leurs horaires, 3 patients, une secrétaire et un administrateur. Le détail des
comptes de test est dans `backend/README.md`.
