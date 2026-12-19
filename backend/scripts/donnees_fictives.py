"""Remplit la base avec des données fictives pour le développement et la démonstration.

Ticket : SC-18 · Modéliser la base de données.

Contenu : 4 rôles, 6 spécialités, 8 médecins avec leurs horaires, 3 patients de test,
1 secrétaire et 1 administrateur, soit au moins un compte par rôle.
Toutes les données sont inventées ; les adresses en .test n'existent pas.

Usage, depuis le dossier backend/ et après « alembic upgrade head » :
    python -m scripts.donnees_fictives                  # ne fait rien si la base contient déjà des données
    python -m scripts.donnees_fictives --reinitialiser  # vide les tables puis recharge les données
"""

import argparse
from datetime import datetime, time

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hacher_mot_de_passe
from app.models import (
    CodeRole,
    Horaire,
    Indisponibilite,
    JournalAudit,
    Medecin,
    Patient,
    RendezVous,
    Role,
    Specialite,
    Utilisateur,
    medecin_specialite,
)

MOT_DE_PASSE_DE_TEST = "AtlasSante2026!"

ROLES = [
    (CodeRole.PATIENT, "Patient"),
    (CodeRole.MEDECIN, "Médecin"),
    (CodeRole.SECRETAIRE, "Secrétaire médicale"),
    (CodeRole.ADMIN, "Administrateur"),
]

# (nom, slug) — tuiles de spécialité du prototype Figma
SPECIALITES = [
    ("Médecine générale", "generaliste"),
    ("Cardiologie", "cardiologie"),
    ("Pédiatrie", "pediatrie"),
    ("Dermatologie", "dermatologie"),
    ("Ophtalmologie", "ophtalmologie"),
    ("Chirurgie dentaire", "dentaire"),
]

MATIN = (time(9, 0), time(12, 0))
APRES_MIDI = (time(14, 0), time(17, 0))
SEMAINE = {jour: [MATIN, APRES_MIDI] for jour in range(5)}  # lundi (0) à vendredi (4)

MEDECINS = [
    {
        "prenom": "Salma",
        "nom": "Benali",
        "specialites": ["cardiologie"],
        "duree": 30,
        "presentation": "Cardiologue, suivi de l'hypertension et des troubles du rythme cardiaque.",
        "horaires": SEMAINE,
    },
    {
        "prenom": "Omar",
        "nom": "Berrada",
        "specialites": ["cardiologie"],
        "duree": 30,
        "presentation": "Cardiologue, échographie cardiaque et bilans d'effort.",
        "horaires": {0: [MATIN], 1: [MATIN, APRES_MIDI], 3: [MATIN, APRES_MIDI], 4: [MATIN]},
    },
    {
        "prenom": "Hind",
        "nom": "Lahlou",
        "specialites": ["cardiologie", "generaliste"],
        "duree": 30,
        "presentation": "Médecin généraliste avec une compétence en cardiologie préventive.",
        "horaires": {1: [APRES_MIDI], 2: [MATIN, APRES_MIDI], 4: [APRES_MIDI]},
    },
    {
        "prenom": "Karim",
        "nom": "Alaoui",
        "specialites": ["generaliste"],
        "duree": 20,
        "presentation": "Médecin généraliste, consultations adultes et certificats médicaux.",
        "horaires": SEMAINE,
    },
    {
        "prenom": "Nadia",
        "nom": "Tazi",
        "specialites": ["pediatrie"],
        "duree": 20,
        "presentation": "Pédiatre, suivi du nourrisson et de l'enfant, vaccinations.",
        "horaires": {**SEMAINE, 5: [MATIN]},  # aussi le samedi matin
    },
    {
        "prenom": "Youssef",
        "nom": "El Amrani",
        "specialites": ["dermatologie"],
        "duree": 30,
        "presentation": "Dermatologue, dépistage des grains de beauté et acné.",
        "horaires": {0: [APRES_MIDI], 2: [MATIN, APRES_MIDI], 3: [APRES_MIDI]},
    },
    {
        "prenom": "Leila",
        "nom": "Chraibi",
        "specialites": ["ophtalmologie"],
        "duree": 30,
        "presentation": "Ophtalmologue, contrôle de la vue et suivi du glaucome.",
        "horaires": {0: [MATIN, APRES_MIDI], 2: [MATIN], 4: [MATIN, APRES_MIDI]},
    },
    {
        "prenom": "Mehdi",
        "nom": "Ouazzani",
        "specialites": ["dentaire"],
        "duree": 45,
        "presentation": "Chirurgien-dentiste, soins conservateurs et détartrage.",
        "horaires": {jour: [MATIN, APRES_MIDI] for jour in range(4)},  # lundi à jeudi
    },
]

PATIENTS = [
    ("Sara", "Bennani", "patient@atlas-sante.test", "0600000001"),
    ("Hamza", "Idrissi", "hamza.idrissi@atlas-sante.test", "0600000002"),
    ("Imane", "Kettani", "imane.kettani@atlas-sante.test", "0600000003"),
]

PERSONNEL = [
    (CodeRole.SECRETAIRE, "Khadija", "Naciri", "secretaire@atlas-sante.test"),
    (CodeRole.ADMIN, "Administrateur", "Atlas", "admin@atlas-sante.test"),
]


def adresse_medecin(prenom: str, nom: str) -> str:
    return f"{prenom}.{nom}".lower().replace(" ", "") + "@atlas-sante.test"


def base_contient_des_donnees(session: Session) -> bool:
    return session.scalar(select(func.count()).select_from(Role)) > 0


def vider_tables(session: Session) -> None:
    """Supprime les lignes dans l'ordre inverse des dépendances (clés étrangères)."""
    for table in (
        JournalAudit,
        RendezVous,
        Indisponibilite,
        Horaire,
        medecin_specialite,
        Medecin,
        Patient,
        Utilisateur,
        Specialite,
        Role,
    ):
        session.execute(delete(table))


def charger_donnees(session: Session) -> dict[str, int]:
    empreinte = hacher_mot_de_passe(MOT_DE_PASSE_DE_TEST)  # même mot de passe pour tous les comptes de test

    roles = {code: Role(code=code, libelle=libelle) for code, libelle in ROLES}
    session.add_all(roles.values())

    specialites = {slug: Specialite(nom=nom, slug=slug) for nom, slug in SPECIALITES}
    session.add_all(specialites.values())

    for donnees in MEDECINS:
        compte = Utilisateur(
            email=adresse_medecin(donnees["prenom"], donnees["nom"]),
            mot_de_passe_hash=empreinte,
            prenom=donnees["prenom"],
            nom=donnees["nom"],
            role=roles[CodeRole.MEDECIN],
        )
        medecin = Medecin(
            utilisateur=compte,
            presentation=donnees["presentation"],
            duree_creneau_minutes=donnees["duree"],
            specialites=[specialites[slug] for slug in donnees["specialites"]],
            horaires=[
                Horaire(jour_semaine=jour, heure_debut=debut, heure_fin=fin)
                for jour, plages in donnees["horaires"].items()
                for debut, fin in plages
            ],
        )
        session.add(medecin)

    maintenant = datetime.now().replace(microsecond=0)
    for prenom, nom, email, telephone in PATIENTS:
        compte = Utilisateur(
            email=email,
            mot_de_passe_hash=empreinte,
            prenom=prenom,
            nom=nom,
            telephone=telephone,
            role=roles[CodeRole.PATIENT],
        )
        session.add(Patient(utilisateur=compte, consentement_donnees_le=maintenant))

    for code, prenom, nom, email in PERSONNEL:
        session.add(Utilisateur(email=email, mot_de_passe_hash=empreinte, prenom=prenom, nom=nom, role=roles[code]))

    session.flush()
    return {
        "rôles": len(ROLES),
        "spécialités": len(SPECIALITES),
        "médecins": len(MEDECINS),
        "patients": len(PATIENTS),
        "personnel": len(PERSONNEL),
    }


def main() -> None:
    analyseur = argparse.ArgumentParser(description="Charge les données fictives d'Atlas Santé.")
    analyseur.add_argument("--reinitialiser", action="store_true", help="vider les tables avant de charger")
    options = analyseur.parse_args()

    with SessionLocal() as session:
        if base_contient_des_donnees(session) and not options.reinitialiser:
            print("La base contient déjà des données : rien à faire (option --reinitialiser pour tout recharger).")
            return
        if options.reinitialiser:
            vider_tables(session)
        compteurs = charger_donnees(session)
        session.commit()

    print("Données fictives chargées :", ", ".join(f"{n} {nom}" for nom, n in compteurs.items()))
    print(f"Mot de passe de tous les comptes de test : {MOT_DE_PASSE_DE_TEST}")
    print("  patient    : patient@atlas-sante.test")
    print(f"  médecin    : {adresse_medecin('Salma', 'Benali')}")
    print("  secrétaire : secretaire@atlas-sante.test")
    print("  admin      : admin@atlas-sante.test")


if __name__ == "__main__":
    main()
