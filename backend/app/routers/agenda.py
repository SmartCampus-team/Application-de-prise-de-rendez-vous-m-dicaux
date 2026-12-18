from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole, Utilisateur
from app.schemas.agenda import Agenda
from app.services.agenda_service import AgendaService, PeriodeInvalide

TAG = {"name": "agenda", "description": "Agenda du médecin connecté (BF14, BNF05)"}

router = APIRouter(tags=[TAG["name"]])


def get_agenda_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> AgendaService:
    return AgendaService(session, horloge)


@router.get(
    "/medecins/moi/agenda",
    response_model=Agenda,
    summary="Mon agenda, jour par jour : rendez-vous (patient, motif), créneaux libres, périodes bloquées (BF14)",
    responses={status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Période invalide ou de plus de 31 jours"}},
)
def lire_mon_agenda(
    debut: date | None = Query(None, description="Premier jour (AAAA-MM-JJ) ; par défaut le lundi de la semaine"),
    fin: date | None = Query(None, description="Dernier jour inclus ; par défaut 6 jours après le début"),
    medecin: Utilisateur = Depends(exiger_role(CodeRole.MEDECIN)),
    service: AgendaService = Depends(get_agenda_service),
) -> Agenda:
    try:
        return service.agenda(medecin.medecin, debut, fin)
    except PeriodeInvalide as erreur:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(erreur)) from None
