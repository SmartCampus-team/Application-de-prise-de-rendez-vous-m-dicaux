from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import RendezVous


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
