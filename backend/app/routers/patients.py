from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole
from app.schemas.patients import FichePatient, NouveauPatient, PatientTrouve
from app.services.patients_service import PatientsService

router = APIRouter(
    prefix="/secretariat/patients", tags=["secrétariat"], dependencies=[Depends(exiger_role(CodeRole.SECRETAIRE))]
)


def get_service(session: Session = Depends(get_db), horloge=Depends(get_horloge)) -> PatientsService:
    return PatientsService(session, horloge)


@router.get("", response_model=list[PatientTrouve], summary="Rechercher un patient : nom, téléphone ou e-mail (BF16)")
def rechercher(
    q: str = Query(min_length=2, max_length=100, description="Nom, prénom, numéro de téléphone ou adresse e-mail"),
    service: PatientsService = Depends(get_service),
) -> list[PatientTrouve]:
    return service.rechercher(q)


@router.get("/{patient_id}", response_model=FichePatient, summary="Fiche d'un patient et ses rendez-vous (BF16)")
def lire_la_fiche(patient_id: int, service: PatientsService = Depends(get_service)) -> FichePatient:
    return service.fiche(patient_id)


@router.post(
    "",
    response_model=PatientTrouve,
    status_code=status.HTTP_201_CREATED,
    summary="Créer la fiche d'un patient qui appelle, sans mot de passe (US22, BNF04)",
    responses={status.HTTP_409_CONFLICT: {"description": "Adresse e-mail déjà utilisée (RG01)"}},
)
def creer_une_fiche(demande: NouveauPatient, service: PatientsService = Depends(get_service)) -> PatientTrouve:
    return service.creer(demande)
