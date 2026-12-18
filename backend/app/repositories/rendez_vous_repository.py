from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import RendezVous, StatutRendezVous


class RendezVousRepository:
    """Lecture des rendez-vous, toujours filtrée par propriétaire côté patient (BNF02)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def lister_pour_patient(self, patient_id: int) -> list[RendezVous]:
        requete = select(RendezVous).where(RendezVous.patient_id == patient_id).order_by(RendezVous.date_heure)
        return list(self.session.scalars(requete))

    def par_id_pour_patient(self, rendez_vous_id: int, patient_id: int) -> RendezVous | None:
        """Le rendez-vous s'il appartient à ce patient, sinon None : l'API répondra comme s'il n'existait pas."""
        requete = select(RendezVous).where(RendezVous.id == rendez_vous_id, RendezVous.patient_id == patient_id)
        return self.session.scalar(requete)

    def a_venir_du_patient(self, patient_id: int, maintenant: datetime) -> list[RendezVous]:
        """Rendez-vous « À venir » du patient qui ne sont pas encore terminés à cet instant (RG06)."""
        requete = (
            select(RendezVous)
            .where(
                RendezVous.patient_id == patient_id,
                RendezVous.statut == StatutRendezVous.A_VENIR,
                RendezVous.date_heure > maintenant - timedelta(hours=4),
            )
            .order_by(RendezVous.date_heure)
        )
        return [r for r in self.session.scalars(requete) if r.date_heure + timedelta(minutes=r.duree_minutes) > maintenant]

    def historique_du_patient(self, patient_id: int) -> list[RendezVous]:
        """Terminés, annulés et absents, du plus récent au plus ancien (écran 10, US14)."""
        requete = (
            select(RendezVous)
            .where(RendezVous.patient_id == patient_id, RendezVous.statut != StatutRendezVous.A_VENIR)
            .order_by(RendezVous.date_heure.desc())
        )
        return list(self.session.scalars(requete))
