"""Annulation d'un rendez-vous par le patient (US15, BF10).

- RG08 : en ligne, seulement s'il reste plus de 3 heures ; sinon, le patient appelle le secrétariat ;
- RG09 : le rendez-vous passe « Annulé » et `actif` devient NULL : le créneau est aussitôt libre ;
- RG12 : rien n'est supprimé, le rendez-vous reste dans l'historique ;
- BNF13 : l'annulation est écrite dans le journal d'audit, dans la même transaction.
"""

from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import RendezVous, StatutRendezVous, Utilisateur
from app.repositories.rendez_vous_repository import RendezVousRepository
from app.services.creneaux_service import maintenant_clinique
from app.services.journal_service import JournalService, instantane
from app.services.regles import DELAI_MODIFICATION
from app.services.reservation_service import ReservationRefusee as Refus


def verifier_changement_en_ligne(rendez_vous: RendezVous, maintenant: datetime, participe: str) -> None:
    """Le patient peut-il encore changer ce rendez-vous lui-même ? `participe` : « annulé » ou « modifié »."""
    if rendez_vous.statut == StatutRendezVous.ANNULE:
        raise Refus(409, "Ce rendez-vous est déjà annulé.")
    if rendez_vous.statut != StatutRendezVous.A_VENIR or rendez_vous.date_heure <= maintenant:
        raise Refus(409, f"Ce rendez-vous est passé : il ne peut plus être {participe}.")
    if rendez_vous.date_heure - maintenant <= DELAI_MODIFICATION:
        raise Refus(
            409,
            f"Moins de 3 heures avant le rendez-vous, il ne peut plus être {participe} en ligne (RG08). "
            "Appelez le secrétariat de la clinique.",
        )


class AnnulationService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.horloge = horloge
        self.repository = RendezVousRepository(session)
        self.journal = JournalService(session, horloge)

    def annuler(self, rendez_vous_id: int, auteur: Utilisateur) -> RendezVous:
        rendez_vous = self.repository.par_id_pour_patient(rendez_vous_id, auteur.patient.id)
        if rendez_vous is None:
            raise Refus(404, "Rendez-vous introuvable.")
        verifier_changement_en_ligne(rendez_vous, self.horloge(), "annulé")
        avant = instantane(rendez_vous)
        rendez_vous.statut = StatutRendezVous.ANNULE  # actif devient NULL : créneau libéré (RG09)
        self.journal.annulation(rendez_vous, auteur, avant)
        self.session.commit()
        return rendez_vous
