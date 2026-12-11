from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Horaire, Medecin, Utilisateur


class HorairesRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def medecin(self, medecin_id: int) -> Medecin | None:
        requete = (
            select(Medecin)
            .where(Medecin.id == medecin_id)
            .options(joinedload(Medecin.utilisateur), selectinload(Medecin.horaires))
        )
        return self.session.scalar(requete)

    def medecins_actifs(self) -> list[Medecin]:
        requete = (
            select(Medecin)
            .join(Medecin.utilisateur)
            .where(Utilisateur.actif.is_(True))
            .options(joinedload(Medecin.utilisateur))
            .order_by(Utilisateur.nom, Utilisateur.prenom)
        )
        return list(self.session.scalars(requete))

    def remplacer(self, medecin: Medecin, duree: int, plages: list[Horaire]) -> None:
        medecin.duree_creneau_minutes = duree
        medecin.horaires = plages  # delete-orphan : les anciennes plages sont supprimées
        self.session.commit()
