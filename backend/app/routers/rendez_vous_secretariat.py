from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole, Patient, Utilisateur
from app.schemas.journal import DetailRendezVous, RendezVousResume
from app.schemas.rendez_vous import DemandeNouveauCreneau
from app.schemas.rendez_vous_secretariat import ReservationSecretariat
from app.services.changement_secretariat_service import ChangementSecretariatService
from app.services.reservation_service import ReservationRefusee, ReservationService

reserve_secretariat = exiger_role(CodeRole.SECRETAIRE)
router = APIRouter(prefix="/secretariat/rendez-vous", tags=["secrétariat"], dependencies=[Depends(reserve_secretariat)])


def get_reservation_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> ReservationService:
    return ReservationService(session, horloge, secretariat=True)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=RendezVousResume,
    summary="Prendre un rendez-vous pour un patient, jusqu'au début du créneau (US22, RG05, RG06)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Patient ou médecin introuvable"},
        status.HTTP_409_CONFLICT: {"description": "Créneau déjà pris (RG05) ou autre rendez-vous du patient (RG06)"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Motif invalide, créneau passé ou hors horaires"},
    },
)
def reserver_pour_un_patient(
    demande: ReservationSecretariat,
    secretaire: Utilisateur = Depends(reserve_secretariat),
    service: ReservationService = Depends(get_reservation_service),
) -> RendezVousResume:
    patient = service.session.get(Patient, demande.patient_id)
    if patient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient introuvable.")
    try:
        rendez_vous = service.reserver(secretaire, demande, patient)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return RendezVousResume.depuis(rendez_vous)


def get_changement_service(
    session: Session = Depends(get_db), horloge=Depends(get_horloge)
) -> ChangementSecretariatService:
    return ChangementSecretariatService(session, horloge)


@router.patch(
    "/{rendez_vous_id}/annulation",
    response_model=DetailRendezVous,
    summary="Annuler un rendez-vous à la demande du patient, jusqu'à son début (US23, RG09, RG12)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu"},
        status.HTTP_409_CONFLICT: {"description": "Déjà annulé, commencé ou passé"},
    },
)
def annuler(
    rendez_vous_id: int,
    secretaire: Utilisateur = Depends(reserve_secretariat),
    service: ChangementSecretariatService = Depends(get_changement_service),
) -> DetailRendezVous:
    try:
        rendez_vous = service.annuler(rendez_vous_id, secretaire)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return DetailRendezVous.depuis(rendez_vous, service.horloge())


@router.patch(
    "/{rendez_vous_id}/creneau",
    response_model=DetailRendezVous,
    summary="Déplacer un rendez-vous sur un autre créneau du même médecin, jusqu'à son début (US23, RG05, RG06)",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu"},
        status.HTTP_409_CONFLICT: {"description": "Créneau pris, autre rendez-vous du patient, ou déjà commencé"},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Créneau passé, hors horaires ou identique"},
    },
)
def deplacer(
    rendez_vous_id: int,
    demande: DemandeNouveauCreneau,
    secretaire: Utilisateur = Depends(reserve_secretariat),
    service: ChangementSecretariatService = Depends(get_changement_service),
) -> DetailRendezVous:
    try:
        rendez_vous = service.deplacer(rendez_vous_id, secretaire, demande.debut)
    except ReservationRefusee as refus:
        raise HTTPException(refus.statut, refus.message) from None
    return DetailRendezVous.depuis(rendez_vous, service.horloge())
