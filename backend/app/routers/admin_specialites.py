from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole
from app.schemas.admin_specialites import ModificationSpecialite, NouvelleSpecialite, SpecialiteAdmin
from app.services.admin_specialites_service import AdminSpecialitesService

TAG = {"name": "administration", "description": "Espace administrateur : spécialités, médecins, comptes (rôle admin)"}

router = APIRouter(prefix="/admin/specialites", tags=[TAG["name"]], dependencies=[Depends(exiger_role(CodeRole.ADMIN))])


def get_service(session: Session = Depends(get_db)) -> AdminSpecialitesService:
    return AdminSpecialitesService(session)


@router.get("", response_model=list[SpecialiteAdmin], summary="Lister toutes les spécialités, actives ou non")
def lister(service: AdminSpecialitesService = Depends(get_service)) -> list[SpecialiteAdmin]:
    return service.lister()


@router.post("", response_model=SpecialiteAdmin, status_code=status.HTTP_201_CREATED, summary="Ajouter une spécialité")
def creer(demande: NouvelleSpecialite, service: AdminSpecialitesService = Depends(get_service)) -> SpecialiteAdmin:
    return service.creer(demande)


@router.patch("/{specialite_id}", response_model=SpecialiteAdmin, summary="Renommer, désactiver ou réactiver")
def modifier(
    specialite_id: int, demande: ModificationSpecialite, service: AdminSpecialitesService = Depends(get_service)
) -> SpecialiteAdmin:
    return service.modifier(specialite_id, demande)


@router.delete(
    "/{specialite_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une spécialité qui n'est rattachée à aucun médecin",
)
def supprimer(specialite_id: int, service: AdminSpecialitesService = Depends(get_service)) -> Response:
    service.supprimer(specialite_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
