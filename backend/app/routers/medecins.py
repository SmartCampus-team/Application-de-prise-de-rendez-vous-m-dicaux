from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.medecin_repository import MedecinRepository
from app.repositories.specialite_repository import SpecialiteRepository
from app.schemas.medecin import MedecinResume, SpecialiteResume
from app.services.medecin_service import MedecinService

TAG = {"name": "médecins", "description": "Recherche de médecins, spécialités et disponibilités (pages publiques)"}

router = APIRouter(tags=[TAG["name"]])


def get_medecin_service(session: Session = Depends(get_db)) -> MedecinService:
    return MedecinService(MedecinRepository(session), SpecialiteRepository(session))


@router.get("/specialites", response_model=list[SpecialiteResume], summary="Lister les spécialités actives")
def lister_specialites(service: MedecinService = Depends(get_medecin_service)) -> list[SpecialiteResume]:
    return service.lister_specialites()


@router.get(
    "/medecins",
    response_model=list[MedecinResume],
    summary="Lister les médecins actifs, filtrés par spécialité et par nom (BF04, BF05)",
)
def lister_medecins(
    specialite: str | None = Query(
        None, pattern=r"^[a-z0-9-]{1,60}$", description="Slug de la spécialité, par exemple cardiologie"
    ),
    q: str | None = Query(
        None, min_length=2, max_length=100, description="Nom ou partie du nom, sans tenir compte des accents"
    ),
    service: MedecinService = Depends(get_medecin_service),
) -> list[MedecinResume]:
    return service.lister(specialite, q)
