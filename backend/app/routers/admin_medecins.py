from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole
from app.schemas.admin_medecins import MedecinAdmin, MedecinCree, ModificationMedecin, NouveauMedecin
from app.services.admin_medecins_service import AdminMedecinsService

router = APIRouter(prefix="/admin/medecins", tags=["administration"], dependencies=[Depends(exiger_role(CodeRole.ADMIN))])


def get_service(session: Session = Depends(get_db)) -> AdminMedecinsService:
    return AdminMedecinsService(session)


@router.get("", response_model=list[MedecinAdmin], summary="Lister tous les médecins, actifs ou non")
def lister(service: AdminMedecinsService = Depends(get_service)) -> list[MedecinAdmin]:
    return service.lister()


@router.post(
    "",
    response_model=MedecinCree,
    status_code=status.HTTP_201_CREATED,
    summary="Ajouter un médecin et créer son compte avec un mot de passe provisoire (BF22, RG02, RG03)",
)
def creer(demande: NouveauMedecin, service: AdminMedecinsService = Depends(get_service)) -> MedecinCree:
    return service.creer(demande)


@router.patch(
    "/{medecin_id}",
    response_model=MedecinAdmin,
    summary="Modifier un médecin, le désactiver (actif=false) ou le réactiver",
)
def modifier(
    medecin_id: int, demande: ModificationMedecin, service: AdminMedecinsService = Depends(get_service)
) -> MedecinAdmin:
    return service.modifier(medecin_id, demande)
