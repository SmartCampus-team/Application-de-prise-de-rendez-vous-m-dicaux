from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole, Utilisateur
from app.repositories.rendez_vous_repository import RendezVousRepository
from app.schemas.rendez_vous import RendezVousLu

TAG = {"name": "mes rendez-vous", "description": "Rendez-vous du patient connecté : confirmation, à venir, historique"}

router = APIRouter(prefix="/moi/rendez-vous", tags=[TAG["name"]])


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
) -> RendezVousLu:
    rendez_vous = RendezVousRepository(session).par_id_pour_patient(rendez_vous_id, patient.patient.id)
    if rendez_vous is None:  # même réponse qu'un rendez-vous inexistant : on ne révèle rien (BNF02)
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rendez-vous introuvable.")
    return RendezVousLu.depuis(rendez_vous)
