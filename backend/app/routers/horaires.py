from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole, Utilisateur
from app.repositories.horaires_repository import HorairesRepository
from app.schemas.horaires import HorairesMedecin, MedecinGere, MiseAJourHoraires
from app.services.horaires_service import HorairesService

TAG = {"name": "horaires", "description": "Horaires de consultation des médecins (médecin, secrétariat)"}

router = APIRouter(tags=[TAG["name"]])

personnel_soignant = exiger_role(CodeRole.MEDECIN, CodeRole.SECRETAIRE)


def get_horaires_service(session: Session = Depends(get_db)) -> HorairesService:
    return HorairesService(HorairesRepository(session))


@router.get(
    "/horaires/medecins",
    response_model=list[MedecinGere],
    summary="Médecins dont je peux gérer les horaires (moi-même, ou tous pour le secrétariat)",
)
def lister_medecins_geres(
    utilisateur: Utilisateur = Depends(personnel_soignant),
    service: HorairesService = Depends(get_horaires_service),
) -> list[MedecinGere]:
    return service.medecins_geres(utilisateur)


@router.get("/medecins/{medecin_id}/horaires", response_model=HorairesMedecin, summary="Lire les horaires d'un médecin")
def lire_horaires(
    medecin_id: int,
    utilisateur: Utilisateur = Depends(personnel_soignant),
    service: HorairesService = Depends(get_horaires_service),
) -> HorairesMedecin:
    return service.lire(utilisateur, medecin_id)


@router.put(
    "/medecins/{medecin_id}/horaires",
    response_model=HorairesMedecin,
    summary="Remplacer les horaires hebdomadaires et la durée de créneau (BF15, RG04)",
)
def remplacer_horaires(
    medecin_id: int,
    demande: MiseAJourHoraires,
    utilisateur: Utilisateur = Depends(personnel_soignant),
    service: HorairesService = Depends(get_horaires_service),
) -> HorairesMedecin:
    return service.remplacer(utilisateur, medecin_id, demande)
