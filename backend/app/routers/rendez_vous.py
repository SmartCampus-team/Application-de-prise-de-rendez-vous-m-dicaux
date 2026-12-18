from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole, Utilisateur
from app.schemas.rendez_vous import DemandeNouveauCreneau, DemandeReservation, RendezVousLu
from app.services.annulation_service import AnnulationService
from app.services.modification_service import ModificationService
from app.services.reservation_service import ReservationRefusee, ReservationService

TAG = {"name": "rendez-vous", "description": "Réservation, modification et annulation d'un rendez-vous (patient)"}

router = APIRouter(tags=[TAG["name"]])


def get_reservation_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> ReservationService:
    return ReservationService(session, horloge)


@router.post(
    "/rendez-vous",
    status_code=status.HTTP_201_CREATED,
    response_model=RendezVousLu,
    summary="Réserver un créneau libre avec un motif (BF07, RG05, RG06, RG07)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Médecin inconnu ou désactivé"},
        status.HTTP_409_CONFLICT: {"description": "Créneau déjà pris (RG05) ou autre rendez-vous du patient (RG06)"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Motif invalide, créneau hors horaires ou hors délai (RG07)"},
    },
)
def reserver(
    demande: DemandeReservation,
    patient: Utilisateur = Depends(exiger_role(CodeRole.PATIENT)),
    service: ReservationService = Depends(get_reservation_service),
) -> RendezVousLu:
    try:
        rendez_vous = service.reserver(patient, demande)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return RendezVousLu.depuis(rendez_vous, service.creneaux.horloge())


def get_annulation_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> AnnulationService:
    return AnnulationService(session, horloge)


@router.patch(
    "/rendez-vous/{rendez_vous_id}/annulation",
    response_model=RendezVousLu,
    summary="Annuler un de mes rendez-vous (BF10, RG08, RG09, RG12)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu ou d'un autre patient"},
        status.HTTP_409_CONFLICT: {"description": "Déjà annulé, passé, ou à moins de 3 heures (RG08)"},
    },
)
def annuler(
    rendez_vous_id: int,
    patient: Utilisateur = Depends(exiger_role(CodeRole.PATIENT)),
    service: AnnulationService = Depends(get_annulation_service),
) -> RendezVousLu:
    try:
        rendez_vous = service.annuler(rendez_vous_id, patient)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return RendezVousLu.depuis(rendez_vous, service.horloge())


def get_modification_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> ModificationService:
    return ModificationService(session, horloge)


@router.patch(
    "/rendez-vous/{rendez_vous_id}/creneau",
    response_model=RendezVousLu,
    summary="Déplacer un de mes rendez-vous sur un autre créneau du même médecin (BF09, RG05 à RG08)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu ou d'un autre patient"},
        status.HTTP_409_CONFLICT: {"description": "Créneau pris, autre rendez-vous du patient, ou moins de 3 heures"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Créneau hors horaires ou hors délai (RG07)"},
    },
)
def modifier(
    rendez_vous_id: int,
    demande: DemandeNouveauCreneau,
    patient: Utilisateur = Depends(exiger_role(CodeRole.PATIENT)),
    service: ModificationService = Depends(get_modification_service),
) -> RendezVousLu:
    try:
        rendez_vous = service.modifier(rendez_vous_id, patient, demande.debut)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return RendezVousLu.depuis(rendez_vous, service.horloge())
