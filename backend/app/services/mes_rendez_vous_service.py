"""Rendez-vous du patient connecté (US13 : à venir)."""

from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import RendezVous
from app.repositories.rendez_vous_repository import RendezVousRepository
from app.services.creneaux_service import maintenant_clinique


class MesRendezVousService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.repository = RendezVousRepository(session)
        self.horloge = horloge

    def a_venir(self, patient_id: int, limite: int | None = None) -> list[RendezVous]:
        """« À venir » pas encore terminés, du plus proche au plus lointain (écran 09)."""
        return self.repository.a_venir_du_patient(patient_id, self.horloge())[:limite]
