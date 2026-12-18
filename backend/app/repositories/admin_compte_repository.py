from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import CodeRole, Role, Utilisateur


class AdminCompteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister(self, role: CodeRole | None = None) -> list[Utilisateur]:
        requete = (
            select(Utilisateur)
            .join(Utilisateur.role)
            .options(joinedload(Utilisateur.role))
            .order_by(Utilisateur.nom, Utilisateur.prenom)
        )
        if role is not None:
            requete = requete.where(Role.code == role)
        return list(self.session.scalars(requete))

    def par_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.session.get(Utilisateur, utilisateur_id, options=[joinedload(Utilisateur.role)])

    def email_pris(self, email: str) -> bool:
        requete = select(Utilisateur.id).where(func.lower(Utilisateur.email) == email.lower())
        return self.session.scalar(requete) is not None

    def role(self, code: CodeRole) -> Role:
        return self.session.scalar(select(Role).where(Role.code == code)) or Role(code=code, libelle=code.value)

    def nombre_admins_actifs(self) -> int:
        requete = (
            select(func.count())
            .select_from(Utilisateur)
            .join(Utilisateur.role)
            .where(Role.code == CodeRole.ADMIN, Utilisateur.actif.is_(True))
        )
        return self.session.scalar(requete)
