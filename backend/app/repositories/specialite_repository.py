from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Specialite


class SpecialiteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister_actives(self) -> list[Specialite]:
        requete = select(Specialite).where(Specialite.active.is_(True)).order_by(Specialite.nom)
        return list(self.session.scalars(requete))
