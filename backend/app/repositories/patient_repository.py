from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Medecin, Patient, RendezVous, StatutRendezVous


class PatientRepository:
    """Lectures des fiches patients pour le secrétariat (US24)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def tous(self) -> list[Patient]:
        """Toutes les fiches, avec leur compte : la recherche sans accents se fait ensuite en Python (US07)."""
        return list(self.session.scalars(select(Patient).options(joinedload(Patient.utilisateur))))

    def par_id(self, patient_id: int) -> Patient | None:
        return self.session.get(Patient, patient_id, options=[joinedload(Patient.utilisateur)])

    def prochains_rendez_vous(self, patient_ids: list[int], maintenant: datetime) -> dict[int, datetime]:
        requete = (
            select(RendezVous.patient_id, func.min(RendezVous.date_heure))
            .where(
                RendezVous.patient_id.in_(patient_ids),
                RendezVous.statut == StatutRendezVous.A_VENIR,
                RendezVous.date_heure >= maintenant,
            )
            .group_by(RendezVous.patient_id)
        )
        return dict(self.session.execute(requete).all())

    def rendez_vous(self, patient_id: int) -> list[RendezVous]:
        requete = (
            select(RendezVous)
            .where(RendezVous.patient_id == patient_id)
            .options(
                joinedload(RendezVous.medecin).options(
                    joinedload(Medecin.utilisateur), selectinload(Medecin.specialites)
                )
            )
            .order_by(RendezVous.date_heure)
        )
        return list(self.session.scalars(requete).unique())
