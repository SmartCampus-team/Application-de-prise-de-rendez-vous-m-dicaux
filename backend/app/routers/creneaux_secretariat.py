from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole
from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.routers.disponibilites import lire_creneaux
from app.schemas.disponibilites import DisponibilitesJour
from app.services.creneaux_service import DELAI_SECRETARIAT, CreneauxService

router = APIRouter(
    prefix="/secretariat", tags=["secrétariat"], dependencies=[Depends(exiger_role(CodeRole.SECRETAIRE))]
)


def get_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> CreneauxService:
    return CreneauxService(DisponibilitesRepository(session), horloge, DELAI_SECRETARIAT)


@router.get(
    "/medecins/{medecin_id}/creneaux",
    response_model=DisponibilitesJour,
    summary="Créneaux libres d'un médecin pour le secrétariat : jusqu'au début du créneau, sans délai de 4 heures",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Médecin inconnu ou désactivé"}},
)
def lire_creneaux_secretariat(
    medecin_id: int,
    jour: date | None = Query(None, alias="date", description="AAAA-MM-JJ ; aujourd'hui par défaut"),
    service: CreneauxService = Depends(get_service),
) -> DisponibilitesJour:
    return lire_creneaux(medecin_id, jour, service)  # même réponse que la page publique, autres bornes (US23)
