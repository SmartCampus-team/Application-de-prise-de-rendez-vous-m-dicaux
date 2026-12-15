from enum import StrEnum

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole, Utilisateur
from app.repositories.rendez_vous_repository import RendezVousRepository
from app.schemas.rendez_vous import RendezVousLu
from app.services.mes_rendez_vous_service import MesRendezVousService

TAG = {"name": "mes rendez-vous", "description": "Rendez-vous du patient connecté : confirmation, à venir, historique"}

router = APIRouter(prefix="/moi/rendez-vous", tags=[TAG["name"]])


class Periode(StrEnum):
    A_VENIR = "a_venir"


def get_mes_rendez_vous_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> MesRendezVousService:
    return MesRendezVousService(session, horloge)


@router.get(
    "",
    response_model=list[RendezVousLu],
    summary="Mes rendez-vous à venir, du plus proche au plus lointain (BF11, RG08)",
)
def lister_mes_rendez_vous(
    periode: Periode = Query(Periode.A_VENIR, description="a_venir : onglet « À venir » (écran 09)"),
    limite: int | None = Query(None, ge=1, le=100, description="1 pour l'encart « prochain rendez-vous » de l'accueil"),
    patient: Utilisateur = Depends(exiger_role(CodeRole.PATIENT)),
    service: MesRendezVousService = Depends(get_mes_rendez_vous_service),
) -> list[RendezVousLu]:
    maintenant = service.horloge()
    return [RendezVousLu.depuis(r, maintenant) for r in service.a_venir(patient.patient.id, limite)]


@router.get(
    "/{rendez_vous_id}",
    response_model=RendezVousLu,
    summary="Un rendez-vous du patient connecté (page de confirmation, BF08)",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu ou d'un autre patient"}},
)
def lire_mon_rendez_vous(
    rendez_vous_id: int,
    patient: Utilisateur = Depends(exiger_role(CodeRole.PATIENT)),
    session: Session = Depends(get_db),
    horloge=Depends(get_horloge),
) -> RendezVousLu:
    rendez_vous = RendezVousRepository(session).par_id_pour_patient(rendez_vous_id, patient.patient.id)
    if rendez_vous is None:  # même réponse qu'un rendez-vous inexistant : on ne révèle rien (BNF02)
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rendez-vous introuvable.")
    return RendezVousLu.depuis(rendez_vous, horloge())
