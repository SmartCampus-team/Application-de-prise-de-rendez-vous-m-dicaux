from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import CodeRole, Medecin, Role, Specialite, Utilisateur


class AdminMedecinRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister(self) -> list[Medecin]:
        requete = (
            select(Medecin)
            .join(Medecin.utilisateur)
            .options(joinedload(Medecin.utilisateur), selectinload(Medecin.specialites))
            .order_by(Utilisateur.nom, Utilisateur.prenom)
        )
        return list(self.session.scalars(requete))

    def par_id(self, medecin_id: int) -> Medecin | None:
        requete = (
            select(Medecin)
            .where(Medecin.id == medecin_id)
            .options(joinedload(Medecin.utilisateur), selectinload(Medecin.specialites))
        )
        return self.session.scalar(requete)

    def email_pris(self, email: str, sauf_utilisateur_id: int | None = None) -> bool:
        requete = select(Utilisateur.id).where(func.lower(Utilisateur.email) == email.lower())
        if sauf_utilisateur_id is not None:
            requete = requete.where(Utilisateur.id != sauf_utilisateur_id)
        return self.session.scalar(requete) is not None

    def specialites_actives(self, ids: list[int]) -> list[Specialite]:
        return list(self.session.scalars(select(Specialite).where(Specialite.id.in_(ids), Specialite.active.is_(True))))

    def role_medecin(self) -> Role:
        role = self.session.scalar(select(Role).where(Role.code == CodeRole.MEDECIN))
        return role or Role(code=CodeRole.MEDECIN, libelle="Médecin")
