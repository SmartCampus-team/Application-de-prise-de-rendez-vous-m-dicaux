from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.horloge import get_horloge
from app.models import Medecin
from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.schemas.disponibilites import CreneauLibre, DisponibilitesJour, MedecinDetail
from app.services.creneaux_service import CreneauxService

router = APIRouter(tags=["médecins"])


def get_creneaux_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> CreneauxService:
    return CreneauxService(DisponibilitesRepository(session), horloge)


def medecin_ou_404(medecin_id: int, service: CreneauxService) -> Medecin:
    medecin = service.repository.medecin_actif(medecin_id)
    if medecin is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Médecin introuvable.")
    return medecin


@router.get(
    "/medecins/{medecin_id}",
    response_model=MedecinDetail,
    summary="Fiche d'un médecin actif (écran 06)",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Médecin inconnu ou désactivé"}},
)
def lire_medecin(medecin_id: int, service: CreneauxService = Depends(get_creneaux_service)) -> MedecinDetail:
    return MedecinDetail.depuis(medecin_ou_404(medecin_id, service))


@router.get(
    "/medecins/{medecin_id}/creneaux",
    response_model=DisponibilitesJour,
    summary="Créneaux libres d'un médecin pour un jour (BF06, RG04, RG05, RG07)",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Médecin inconnu ou désactivé"}},
)
def lire_creneaux(
    medecin_id: int,
    jour: date | None = Query(None, alias="date", description="AAAA-MM-JJ ; aujourd'hui par défaut"),
    service: CreneauxService = Depends(get_creneaux_service),
) -> DisponibilitesJour:
    medecin = medecin_ou_404(medecin_id, service)
    maintenant = service.horloge()
    jour = jour or maintenant.date()
    creneaux = service.creneaux_du_jour(medecin, jour)
    _, dernier = service.bornes()
    return DisponibilitesJour(
        medecin_id=medecin.id,
        date=jour,
        duree_minutes=medecin.duree_creneau_minutes,
        creneaux=[CreneauLibre(debut=c.debut, fin=c.fin) for c in creneaux],
        prochain_jour_disponible=None if creneaux else service.prochain_jour_disponible(medecin, apres=jour),
        aujourdhui=maintenant.date(),
        dernier_jour_reservable=dernier.date(),
    )
