from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.repositories.sante_repository import SanteRepository
from app.schemas.sante import EtatSante
from app.services.sante_service import SanteService

TAG = {"name": "santé", "description": "État de l'API et de la base de données"}

router = APIRouter(tags=[TAG["name"]])


def get_sante_service(session: Session = Depends(get_db)) -> SanteService:
    return SanteService(SanteRepository(session), get_settings())


@router.get(
    "/sante",
    response_model=EtatSante,
    summary="Vérifier que l'API et la base de données répondent",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": EtatSante, "description": "Base indisponible"}},
)
def lire_etat(response: Response, service: SanteService = Depends(get_sante_service)) -> EtatSante:
    etat = service.etat()
    if etat.base_de_donnees != "ok":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return etat
