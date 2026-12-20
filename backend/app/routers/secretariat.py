from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.core.horloge import get_horloge
from app.models import CodeRole
from app.repositories.journal_repository import JournalRepository
from app.schemas.journal import ActionRecente, DetailRendezVous

TAG = {
    "name": "secrétariat",
    "description": "Espace secrétariat : planning, patients, rendez-vous pris au téléphone et journal (BNF13)",
}

# Le journal contient les motifs de consultation : secrétariat seulement, jamais l'administrateur
router = APIRouter(
    prefix="/secretariat", tags=[TAG["name"]], dependencies=[Depends(exiger_role(CodeRole.SECRETAIRE))]
)


def get_journal_repository(session: Session = Depends(get_db)) -> JournalRepository:
    return JournalRepository(session)


@router.get(
    "/journal",
    response_model=list[ActionRecente],
    summary="Dernières créations, modifications et annulations de rendez-vous (BNF13)",
)
def lister_dernieres_actions(
    limite: int = Query(20, ge=1, le=100, description="Nombre d'actions, les plus récentes d'abord"),
    repository: JournalRepository = Depends(get_journal_repository),
) -> list[ActionRecente]:
    return [ActionRecente.depuis(entree) for entree in repository.dernieres_actions(limite)]


@router.get(
    "/rendez-vous/{rendez_vous_id}",
    response_model=DetailRendezVous,
    summary="Détail d'un rendez-vous et historique de ses actions (BNF13)",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Rendez-vous inconnu"}},
)
def lire_rendez_vous(
    rendez_vous_id: int, repository: JournalRepository = Depends(get_journal_repository), horloge=Depends(get_horloge)
) -> DetailRendezVous:
    rendez_vous = repository.rendez_vous_avec_journal(rendez_vous_id)
    if rendez_vous is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rendez-vous introuvable.")
    return DetailRendezVous.depuis(rendez_vous, horloge())
