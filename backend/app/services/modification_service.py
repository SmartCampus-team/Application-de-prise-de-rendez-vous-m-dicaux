"""Modification d'un rendez-vous par le patient : un autre créneau chez le même médecin (US16, BF09).

- RG08 : en ligne, seulement s'il reste plus de 3 heures avant le rendez-vous actuel ;
- le nouveau créneau suit les règles de la réservation (RG05, RG06, RG07), contrôlées par ReservationService ;
- le rendez-vous est déplacé en une seule opération (même ligne, nouvelle date) : si la base refuse le
  nouveau créneau, la transaction est annulée et l'ancien créneau reste réservé ;
- BNF13 : l'ancien et le nouveau créneau sont écrits dans le journal d'audit, dans la même transaction.
"""

from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import RendezVous, Utilisateur
from app.services.annulation_service import verifier_changement_en_ligne
from app.services.creneaux_service import maintenant_clinique
from app.services.journal_service import instantane
from app.services.reservation_service import ReservationRefusee as Refus
from app.services.reservation_service import ReservationService


class ModificationService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.reservation = ReservationService(session, horloge)
        self.horloge = horloge

    def modifier(self, rendez_vous_id: int, auteur: Utilisateur, nouveau_debut: datetime) -> RendezVous:
        reservation = self.reservation
        rendez_vous = reservation.rendez_vous.par_id_pour_patient(rendez_vous_id, auteur.patient.id)
        if rendez_vous is None:
            raise Refus(404, "Rendez-vous introuvable.")
        verifier_changement_en_ligne(rendez_vous, self.horloge(), "modifié")
        if nouveau_debut == rendez_vous.date_heure:
            raise Refus(422, "C'est déjà l'heure de votre rendez-vous. Choisissez un autre créneau.")
        medecin = reservation.creneaux.repository.medecin_actif(rendez_vous.medecin_id)
        if medecin is None:
            raise Refus(409, "Ce médecin ne prend plus de rendez-vous en ligne. Appelez le secrétariat de la clinique.")
        reservation.verifier_creneau(medecin, nouveau_debut, auteur.patient, ignorer=rendez_vous)

        avant = instantane(rendez_vous)
        rendez_vous.date_heure = nouveau_debut
        rendez_vous.duree_minutes = medecin.duree_creneau_minutes
        reservation.journal.modification(rendez_vous, auteur, avant)
        reservation.enregistrer()  # tout ou rien : 409 si le nouveau créneau vient d'être pris (US11)
        return rendez_vous
