"""Remplit la base avec des données fictives pour le développement et la démonstration.

Ticket : SC-18 · Modéliser la base de données.

Contenu : 4 rôles, 6 spécialités, 8 médecins avec leurs horaires, 5 patients de test et 1 fiche patient
sans compte en ligne (US22), 1 secrétaire et 1 administrateur, soit au moins un compte par rôle ;
5 rendez-vous de Sara Bennani (patient@atlas-sante.test) pour la recette de l'historique et de la règle
des 3 heures (US14) ; 3 rendez-vous dans l'agenda de Dr Salma Benali (US18).
Toutes les données sont inventées ; les adresses en .test n'existent pas.

Usage, depuis le dossier backend/ et après « alembic upgrade head » :
    python -m scripts.donnees_fictives                  # ne fait rien si la base contient déjà des données
    python -m scripts.donnees_fictives --reinitialiser  # vide les tables puis recharge les données
"""

import argparse
from datetime import date, datetime, time, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hacher_mot_de_passe
from app.models import (
    ActionAudit,
    CodeRole,
    Horaire,
    Indisponibilite,
    JournalAudit,
    Medecin,
    Patient,
    RendezVous,
    Role,
    Specialite,
    StatutRendezVous,
    Utilisateur,
    medecin_specialite,
)
from app.services.creneaux_service import maintenant_clinique
from app.services.journal_service import instantane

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
    ("Nora", "Fassi", "nora.fassi@atlas-sante.test", "0600000004"),
    ("Rachid", "Bennis", "rachid.bennis@atlas-sante.test", "0600000005"),
]

# US22 : fiche créée par le secrétariat au téléphone, sans mot de passe ; la patiente l'active en créant son
# compte en ligne avec la même adresse et le même numéro.
FICHES_SANS_COMPTE = [
    ("Fatima", "Ouali", "fatima.ouali@atlas-sante.test", "0600000006"),
]

PERSONNEL = [
    (CodeRole.SECRETAIRE, "Khadija", "Naciri", "secretaire@atlas-sante.test"),
    (CodeRole.ADMIN, "Administrateur", "Atlas", "admin@atlas-sante.test"),
]


# US14 : rendez-vous de Sara Bennani, datés à partir de l'heure du chargement (ramenés à un jour ouvré), chez des
# médecins que les autres fiches de recette n'utilisent pas. (jours depuis aujourd'hui, heure, médecin, motif, statut)
RENDEZ_VOUS_DE_SARA = [
    (-45, time(10, 0), ("Leila", "Chraibi"), "Contrôle de la vue", StatutRendezVous.TERMINE),
    (-20, time(15, 0), ("Youssef", "El Amrani"), "Grain de beauté à examiner", StatutRendezVous.ABSENT),
    (-10, time(9, 30), ("Hind", "Lahlou"), "Renouvellement d'ordonnance", StatutRendezVous.ANNULE),
    (-1, time(11, 0), ("Karim", "Alaoui"), "Fièvre depuis trois jours", StatutRendezVous.A_VENIR),  # RG11 le clôt
]
DANS_MOINS_DE_3_HEURES = (("Leila", "Chraibi"), "Suivi après la consultation")  # RG08 : plus modifiable en ligne

# US18 : agenda de Dr Salma Benali (compte médecin de test). L'après-midi seulement, et jamais un mardi, pour laisser
# intactes les fiches de recette des sprints 1 et 2 (US09 : « un mardi, 12 créneaux » ; réservations à 09:00).
# (jour de la semaine visé, heure, patient, motif, statut) : le prochain jour de ce nom après aujourd'hui.
AGENDA_DE_BENALI = [
    (2, time(15, 0), "nora.fassi@atlas-sante.test", "Palpitations depuis une semaine", StatutRendezVous.A_VENIR),
    (3, time(16, 0), "rachid.bennis@atlas-sante.test", "Contrôle de la tension artérielle", StatutRendezVous.A_VENIR),
]
DEJA_VU_PAR_BENALI = (time(14, 0), "rachid.bennis@atlas-sante.test", "Essoufflement à l'effort")  # dernier jour ouvré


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

    for prenom, nom, email, telephone in FICHES_SANS_COMPTE:
        compte = Utilisateur(
            email=email,
            mot_de_passe_hash=None,
            prenom=prenom,
            nom=nom,
            telephone=telephone,
            role=roles[CodeRole.PATIENT],
        )
        session.add(Patient(utilisateur=compte, consentement_donnees_le=maintenant))

    for code, prenom, nom, email in PERSONNEL:
        session.add(Utilisateur(email=email, mot_de_passe_hash=empreinte, prenom=prenom, nom=nom, role=roles[code]))

    session.flush()
    rendez_vous = charger_rendez_vous_de_sara(session) + charger_agenda_de_benali(session)
    return {
        "rôles": len(ROLES),
        "spécialités": len(SPECIALITES),
        "médecins": len(MEDECINS),
        "patients": len(PATIENTS) + len(FICHES_SANS_COMPTE),
        "personnel": len(PERSONNEL),
        "rendez-vous": rendez_vous,
    }


def jour_ouvre_avant(jour: date) -> date:
    """Le jour même s'il tombe du lundi au vendredi, sinon le vendredi précédent."""
    while jour.weekday() > 4:
        jour -= timedelta(days=1)
    return jour


def charger_rendez_vous_de_sara(session: Session) -> int:
    """Rendez-vous passés (terminé, absent, annulé, passé encore « À venir ») et un dans moins de 3 heures,
    chacun avec sa création dans le journal d'audit (T11)."""
    sara = session.scalar(select(Utilisateur).where(Utilisateur.email == "patient@atlas-sante.test"))
    medecins = {(m.utilisateur.prenom, m.utilisateur.nom): m for m in session.scalars(select(Medecin))}
    maintenant = maintenant_clinique()
    quart_d_heure = (maintenant + timedelta(hours=2)).replace(second=0)
    bientot = quart_d_heure + timedelta(minutes=-quart_d_heure.minute % 15)
    lignes = [
        (datetime.combine(jour_ouvre_avant(maintenant.date() + timedelta(days=jours)), heure), medecin, motif, statut)
        for jours, heure, medecin, motif, statut in RENDEZ_VOUS_DE_SARA
    ] + [(bientot, *DANS_MOINS_DE_3_HEURES, StatutRendezVous.A_VENIR)]

    for debut, nom_medecin, motif, statut in lignes:
        enregistrer_rendez_vous(session, sara, medecins[nom_medecin], debut, motif, statut, maintenant)
    return len(lignes)


def enregistrer_rendez_vous(session, patient, medecin, debut, motif, statut, maintenant) -> RendezVous:
    """Un rendez-vous réservé en ligne par le patient, avec sa création (et son annulation) dans le journal (T11)."""
    rendez_vous = RendezVous(
        patient_id=patient.patient.id,
        medecin_id=medecin.id,
        date_heure=debut,
        duree_minutes=medecin.duree_creneau_minutes,
        motif=motif,
        statut=StatutRendezVous.A_VENIR,
        cree_par_id=patient.id,
    )
    session.add(rendez_vous)
    session.flush()
    reserve_le = min(debut - timedelta(days=7), maintenant - timedelta(days=2))
    session.add(
        JournalAudit(
            action=ActionAudit.CREATION,
            rendez_vous=rendez_vous,
            auteur_id=patient.id,
            date_heure=reserve_le,
            nouvelle_valeur=instantane(rendez_vous),
        )
    )
    if statut == StatutRendezVous.ANNULE:
        avant = instantane(rendez_vous)
        rendez_vous.statut = statut
        session.add(
            JournalAudit(
                action=ActionAudit.ANNULATION,
                rendez_vous=rendez_vous,
                auteur_id=patient.id,
                date_heure=debut - timedelta(days=2),
                ancienne_valeur=avant,
                nouvelle_valeur=instantane(rendez_vous),
            )
        )
    elif statut != StatutRendezVous.A_VENIR:
        rendez_vous.statut = statut
    session.flush()
    return rendez_vous


def prochain_jour(apres: date, jour_semaine: int) -> date:
    """Le prochain jour de la semaine donné (0 = lundi), strictement après `apres` : de 1 à 7 jours plus tard."""
    return apres + timedelta(days=(jour_semaine - apres.weekday() - 1) % 7 + 1)


def charger_agenda_de_benali(session: Session) -> int:
    """US18 : deux rendez-vous à venir et un rendez-vous terminé dans l'agenda de Dr Salma Benali."""
    benali = session.scalar(select(Utilisateur).where(Utilisateur.email == adresse_medecin("Salma", "Benali"))).medecin
    patients = {u.email: u for u in session.scalars(select(Utilisateur).where(Utilisateur.patient.has()))}
    maintenant = maintenant_clinique()
    heure, email, motif = DEJA_VU_PAR_BENALI
    hier = datetime.combine(jour_ouvre_avant(maintenant.date() - timedelta(days=1)), heure)
    enregistrer_rendez_vous(session, patients[email], benali, hier, motif, StatutRendezVous.TERMINE, maintenant)
    for jour_semaine, heure, email, motif, statut in AGENDA_DE_BENALI:
        debut = datetime.combine(prochain_jour(maintenant.date(), jour_semaine), heure)
        enregistrer_rendez_vous(session, patients[email], benali, debut, motif, statut, maintenant)
    return len(AGENDA_DE_BENALI) + 1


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
    print("  patient    : patient@atlas-sante.test (5 rendez-vous : historique et règle des 3 heures)")
    print(f"  médecin    : {adresse_medecin('Salma', 'Benali')} (agenda : 2 rendez-vous à venir, 1 terminé)")
    print("  secrétaire : secretaire@atlas-sante.test")
    print("  fiche sans compte (US22) : fatima.ouali@atlas-sante.test, 0600000006")
    print("  admin      : admin@atlas-sante.test")


if __name__ == "__main__":
    main()
