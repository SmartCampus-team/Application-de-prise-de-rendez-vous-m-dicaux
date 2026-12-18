from fastapi import APIRouter

from app.core.config import settings
from app.schemas.clinique import Clinique

router = APIRouter(tags=["clinique"])


@router.get("/clinique", response_model=Clinique, summary="Nom, adresse et téléphone de la clinique (page publique)")
def lire_clinique() -> Clinique:
    return Clinique(nom=settings.clinique_nom, adresse=settings.clinique_adresse, telephone=settings.clinique_telephone)
