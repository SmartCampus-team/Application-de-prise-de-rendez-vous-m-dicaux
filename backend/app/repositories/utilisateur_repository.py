from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Utilisateur


class UtilisateurRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def par_email(self, email: str) -> Utilisateur | None:
        requete = (
            select(Utilisateur)
            .options(joinedload(Utilisateur.role))
            .where(func.lower(Utilisateur.email) == email.strip().lower())
        )
        return self.session.scalar(requete)

    def par_id(self, utilisateur_id: int) -> Utilisateur | None:
        requete = select(Utilisateur).options(joinedload(Utilisateur.role)).where(Utilisateur.id == utilisateur_id)
        return self.session.scalar(requete)
