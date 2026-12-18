from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Indisponibilite, Medecin, Patient, RendezVous, Specialite, StatutRendezVous, Utilisateur


class AgendaRepository:
    """Lectures des agendas : médecin connecté (US18) et planning du secrétariat (US21)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def rendez_vous_actifs(self, medecin_ids: list[int], debut: datetime, fin: datetime) -> list[RendezVous]:
        """Rendez-vous non annulés qui commencent dans [debut, fin[ ; un annulé a libéré son créneau (RG09)."""
        requete = (
            select(RendezVous)
            .where(
                RendezVous.medecin_id.in_(medecin_ids),
                RendezVous.actif.is_(True),
                RendezVous.date_heure >= debut,
                RendezVous.date_heure < fin,
            )
            .options(joinedload(RendezVous.patient).joinedload(Patient.utilisateur))
            .order_by(RendezVous.date_heure)
        )
        return list(self.session.scalars(requete))

    def nombre_annulations(self, medecin_ids: list[int], debut: datetime, fin: datetime) -> int:
        requete = select(func.count()).where(
            RendezVous.medecin_id.in_(medecin_ids),
            RendezVous.statut == StatutRendezVous.ANNULE,
            RendezVous.date_heure >= debut,
            RendezVous.date_heure < fin,
        )
        return self.session.scalar(requete)

    def indisponibilites(self, medecin_ids: list[int], debut: datetime, fin: datetime) -> list[Indisponibilite]:
        requete = select(Indisponibilite).where(
            Indisponibilite.medecin_id.in_(medecin_ids), Indisponibilite.debut < fin, Indisponibilite.fin > debut
        )
        return list(self.session.scalars(requete))

    def medecins_actifs(self, specialite: str | None = None, medecin_id: int | None = None) -> list[Medecin]:
        requete = (
            select(Medecin)
            .join(Medecin.utilisateur)
            .where(Utilisateur.actif.is_(True))
            .options(joinedload(Medecin.utilisateur), selectinload(Medecin.specialites), selectinload(Medecin.horaires))
        )
        if specialite:
            requete = requete.where(Medecin.specialites.any(Specialite.slug == specialite))
        if medecin_id:
            requete = requete.where(Medecin.id == medecin_id)
        medecins = list(self.session.scalars(requete).unique())
        return sorted(medecins, key=lambda m: (m.utilisateur.nom, m.utilisateur.prenom))
