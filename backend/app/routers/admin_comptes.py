from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole, Utilisateur
from app.schemas.admin_comptes import CompteAdmin, CompteCree, ModificationCompte, MotDePasseProvisoire, NouveauCompte
from app.services.admin_comptes_service import AdminComptesService

reserve_admin = exiger_role(CodeRole.ADMIN)
router = APIRouter(prefix="/admin/comptes", tags=["administration"], dependencies=[Depends(reserve_admin)])


def get_service(session: Session = Depends(get_db)) -> AdminComptesService:
    return AdminComptesService(session)


@router.get("", response_model=list[CompteAdmin], summary="Lister les comptes, par rôle puis par nom (BF23)")
def lister(
    role: CodeRole | None = None,
    q: str | None = Query(None, min_length=2, max_length=100, description="Nom ou adresse e-mail, sans accents"),
    service: AdminComptesService = Depends(get_service),
) -> list[CompteAdmin]:
    return service.lister(role, q)


@router.post(
    "",
    response_model=CompteCree,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte secrétaire ou administrateur avec un mot de passe provisoire (RG02)",
)
def creer(demande: NouveauCompte, service: AdminComptesService = Depends(get_service)) -> CompteCree:
    return service.creer(demande)


@router.patch(
    "/{compte_id}",
    response_model=CompteAdmin,
    summary="Changer le rôle (secrétaire ou administrateur), désactiver (actif=false) ou réactiver un compte",
)
def modifier(
    compte_id: int,
    demande: ModificationCompte,
    administrateur: Utilisateur = Depends(reserve_admin),
    service: AdminComptesService = Depends(get_service),
) -> CompteAdmin:
    return service.modifier(compte_id, demande, administrateur)


@router.post(
    "/{compte_id}/mot-de-passe-provisoire",
    response_model=MotDePasseProvisoire,
    summary="Remplacer le mot de passe d'un compte par un mot de passe provisoire, montré une seule fois",
)
def nouveau_mot_de_passe(compte_id: int, service: AdminComptesService = Depends(get_service)) -> MotDePasseProvisoire:
    return service.nouveau_mot_de_passe(compte_id)
