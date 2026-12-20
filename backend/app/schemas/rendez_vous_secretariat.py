"""Rendez-vous pris ou changés par le secrétariat pour un patient qui appelle (US22, US23)."""

from app.schemas.rendez_vous import DemandeReservation


class ReservationSecretariat(DemandeReservation):
    patient_id: int  # identifiant de la fiche patient (recherche US24 ou fiche créée au téléphone)
