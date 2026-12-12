from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Specialite, medecin_specialite


class AdminSpecialiteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister_avec_nombre_de_medecins(self) -> list[tuple[Specialite, int]]:
        nombre = func.count(medecin_specialite.c.medecin_id)
        requete = (
            select(Specialite, nombre)
            .outerjoin(medecin_specialite, medecin_specialite.c.specialite_id == Specialite.id)
            .group_by(Specialite.id)
            .order_by(Specialite.nom)
        )
        return [(specialite, total) for specialite, total in self.session.execute(requete)]

    def nombre_de_medecins(self, specialite_id: int) -> int:
        requete = select(func.count()).select_from(medecin_specialite).where(medecin_specialite.c.specialite_id == specialite_id)
        return self.session.scalar(requete)

    def par_id(self, specialite_id: int) -> Specialite | None:
        return self.session.get(Specialite, specialite_id)

    def nom_pris(self, nom: str, sauf_id: int | None = None) -> bool:
        requete = select(Specialite.id).where(func.lower(Specialite.nom) == nom.lower())
        if sauf_id is not None:
            requete = requete.where(Specialite.id != sauf_id)
        return self.session.scalar(requete) is not None

    def slug_pris(self, slug: str) -> bool:
        return self.session.scalar(select(Specialite.id).where(Specialite.slug == slug)) is not None
