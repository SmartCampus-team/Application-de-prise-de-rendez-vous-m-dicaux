from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole
from app.schemas.planning import Planning
from app.services.planning_service import PlanningService

router = APIRouter(
    prefix="/secretariat", tags=["secrétariat"], dependencies=[Depends(exiger_role(CodeRole.SECRETAIRE))]
)


def get_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> PlanningService:
    return PlanningService(session, horloge)


@router.get(
    "/planning",
    response_model=Planning,
    summary="Planning d'un jour, une colonne par médecin : rendez-vous, créneaux libres et bloqués (BF15)",
)
def lire_le_planning(
    date: date | None = Query(None, description="Jour (AAAA-MM-JJ) ; par défaut aujourd'hui, heure de la clinique"),
    specialite: str | None = Query(None, description="Slug d'une spécialité, par exemple « cardiologie »"),
    medecin: int | None = Query(None, description="Identifiant d'un médecin"),
    service: PlanningService = Depends(get_service),
) -> Planning:
    return service.planning(date, specialite, medecin)
