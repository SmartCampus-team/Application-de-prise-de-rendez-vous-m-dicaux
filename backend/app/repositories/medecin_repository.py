from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Medecin, Specialite, Utilisateur


class MedecinRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def lister_actifs(self, specialite: str | None = None) -> list[Medecin]:
        """Médecins dont le compte est actif, triés par nom, avec spécialités et horaires chargés.

        specialite : slug d'une spécialité active (BF05) ; None pour tous les médecins.
        """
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
        if specialite:
            requete = requete.where(
                Medecin.specialites.any((Specialite.slug == specialite) & Specialite.active.is_(True))
            )
        return list(self.session.scalars(requete))
