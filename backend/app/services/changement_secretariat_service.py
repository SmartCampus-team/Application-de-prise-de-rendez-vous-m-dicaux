"""Le secrétariat déplace ou annule un rendez-vous à la demande du patient (US23, BF17).

- Tout rendez-vous à venir, pris en ligne ou au téléphone, jusqu'à son début : RG08 (3 heures) ne vaut que pour
  le patient en ligne, et le nouveau créneau peut être à moins de 4 heures (RG07 en ligne seulement) ;
- le nouveau créneau suit RG05 et RG06, chez le même médecin ;
- RG09 et RG12 comme pour le patient : l'annulation libère le créneau, rien n'est supprimé ;
- BNF13 : la secrétaire est l'auteur de l'action dans le journal, écrite dans la même transaction.
"""

from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import RendezVous, StatutRendezVous, Utilisateur
from app.services.creneaux_service import maintenant_clinique
from app.services.journal_service import instantane
from app.services.reservation_service import ReservationRefusee as Refus
from app.services.reservation_service import ReservationService


class ChangementSecretariatService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.horloge = horloge
        self.reservation = ReservationService(session, horloge, secretariat=True)

    def annuler(self, rendez_vous_id: int, secretaire: Utilisateur) -> RendezVous:
        rendez_vous = self._a_venir(rendez_vous_id, "annulé")
        avant = instantane(rendez_vous)
        rendez_vous.statut = StatutRendezVous.ANNULE  # actif devient NULL : créneau libéré (RG09)
        self.reservation.journal.annulation(rendez_vous, secretaire, avant)
        self.session.commit()
        return rendez_vous

    def deplacer(self, rendez_vous_id: int, secretaire: Utilisateur, nouveau_debut: datetime) -> RendezVous:
        rendez_vous = self._a_venir(rendez_vous_id, "déplacé")
        if nouveau_debut == rendez_vous.date_heure:
            raise Refus(422, "C'est déjà l'heure de ce rendez-vous. Choisissez un autre créneau.")
        medecin = self.reservation.creneaux.repository.medecin_actif(rendez_vous.medecin_id)
        if medecin is None:
            raise Refus(409, "Ce médecin est désactivé : le rendez-vous ne peut qu'être annulé.")
        self.reservation.verifier_creneau(medecin, nouveau_debut, rendez_vous.patient, ignorer=rendez_vous)

        avant = instantane(rendez_vous)
        rendez_vous.date_heure = nouveau_debut
        rendez_vous.duree_minutes = medecin.duree_creneau_minutes
        self.reservation.journal.modification(rendez_vous, secretaire, avant)
        self.reservation.enregistrer()  # tout ou rien : 409 si le nouveau créneau vient d'être pris (US11)
        return rendez_vous

    def _a_venir(self, rendez_vous_id: int, participe: str) -> RendezVous:
        rendez_vous = self.session.get(RendezVous, rendez_vous_id)
        if rendez_vous is None:
            raise Refus(404, "Rendez-vous introuvable.")
        if rendez_vous.statut == StatutRendezVous.ANNULE:
            raise Refus(409, "Ce rendez-vous est déjà annulé.")
        if rendez_vous.statut != StatutRendezVous.A_VENIR or rendez_vous.date_heure <= self.horloge():
            raise Refus(409, f"Ce rendez-vous a commencé ou est passé : il ne peut plus être {participe}.")
        return rendez_vous
