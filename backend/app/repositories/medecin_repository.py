from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Medecin, Utilisateur


class MedecinRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister_actifs(self) -> list[Medecin]:
        """Médecins dont le compte est actif, triés par nom, avec spécialités et horaires chargés."""
        requete = (
            select(Medecin)
            .join(Medecin.utilisateur)
            .where(Utilisateur.actif.is_(True))
            .options(
                joinedload(Medecin.utilisateur),
                selectinload(Medecin.specialites),
                selectinload(Medecin.horaires),
            )
            .order_by(Utilisateur.nom, Utilisateur.prenom)
        )
        return list(self.session.scalars(requete))
