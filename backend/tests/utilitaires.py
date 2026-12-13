"""Fabriques de données pour les tests : comptes, médecins, spécialités, jetons."""

from collections.abc import Iterable
from datetime import datetime, time
from itertools import count

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import creer_jeton, hacher_mot_de_passe
from app.models import CodeRole, Horaire, Medecin, Patient, RendezVous, Role, Specialite, StatutRendezVous, Utilisateur

MOT_DE_PASSE = "MotDePasse123!"
_EMPREINTE = hacher_mot_de_passe(MOT_DE_PASSE)  # calculée une fois : bcrypt est volontairement lent
_numeros = count(1)


def role(session: Session, code: CodeRole) -> Role:
    existant = session.scalar(select(Role).where(Role.code == code))
    if existant:
        return existant
    nouveau = Role(code=code, libelle=code.value.capitalize())
    session.add(nouveau)
    session.flush()
    return nouveau


def creer_utilisateur(
    session: Session,
    code_role: CodeRole = CodeRole.PATIENT,
    email: str | None = None,
    prenom: str = "Test",
    nom: str = "Utilisateur",
    actif: bool = True,
) -> Utilisateur:
    """Crée un compte (avec sa fiche patient ou médecin selon le rôle) ; mot de passe : MOT_DE_PASSE."""
    numero = next(_numeros)
    utilisateur = Utilisateur(
        email=email or f"{code_role.value}{numero}@atlas-sante.test",
        mot_de_passe_hash=_EMPREINTE,
        prenom=prenom,
        nom=nom,
        role=role(session, code_role),
        actif=actif,
    )
    session.add(utilisateur)
    if code_role == CodeRole.PATIENT:
        session.add(Patient(utilisateur=utilisateur))
    elif code_role == CodeRole.MEDECIN:
        session.add(Medecin(utilisateur=utilisateur))
    session.commit()
    return utilisateur


def creer_specialite(session: Session, nom: str, slug: str | None = None, active: bool = True) -> Specialite:
    specialite = Specialite(nom=nom, slug=slug or nom.lower(), active=active)
    session.add(specialite)
    session.commit()
    return specialite


def creer_medecin(
    session: Session,
    prenom: str = "Salma",
    nom: str = "Benali",
    specialites: Iterable[Specialite] = (),
    horaires: Iterable[tuple[int, time, time]] = (),
    duree: int = 30,
    actif: bool = True,
    presentation: str | None = None,
) -> Medecin:
    """Crée un médecin ; horaires = [(jour 0-6, début, fin), …]."""
    utilisateur = creer_utilisateur(session, CodeRole.MEDECIN, prenom=prenom, nom=nom, actif=actif)
    medecin = utilisateur.medecin
    medecin.duree_creneau_minutes = duree
    medecin.presentation = presentation
    medecin.specialites = list(specialites)
    medecin.horaires = [Horaire(jour_semaine=j, heure_debut=d, heure_fin=f) for j, d, f in horaires]
    session.commit()
    return medecin


def entetes(utilisateur: Utilisateur) -> dict[str, str]:
    """En-tête Authorization d'un utilisateur connecté."""
    jeton, _ = creer_jeton(utilisateur.id, utilisateur.role.code.value)
    return {"Authorization": f"Bearer {jeton}"}


def creer_rendez_vous(
    session: Session,
    patient: Utilisateur,
    medecin: Medecin,
    debut: datetime,
    statut: StatutRendezVous = StatutRendezVous.A_VENIR,
    motif: str = "Consultation de contrôle",
) -> RendezVous:
    """Crée un rendez-vous directement en base (sans les règles de réservation), puis lui donne son statut."""
    rendez_vous = RendezVous(
        patient_id=patient.patient.id,
        medecin_id=medecin.id,
        date_heure=debut,
        duree_minutes=medecin.duree_creneau_minutes,
        motif=motif,
        cree_par_id=patient.id,
    )
    session.add(rendez_vous)
    session.commit()
    if statut != StatutRendezVous.A_VENIR:
        rendez_vous.statut = statut
        session.commit()
    return rendez_vous
