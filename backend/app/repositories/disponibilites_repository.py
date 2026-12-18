from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Indisponibilite, Medecin, RendezVous, Utilisateur

# Aucun créneau ne dure plus longtemps : sert à retrouver un rendez-vous commencé avant la période lue
DUREE_MAXIMALE_RENDEZ_VOUS = timedelta(hours=4)


class DisponibilitesRepository:
    """Lectures nécessaires au calcul des créneaux libres (US09)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def medecin_actif(self, medecin_id: int) -> Medecin | None:
        requete = (
            select(Medecin)
            .join(Medecin.utilisateur)
            .where(Medecin.id == medecin_id, Utilisateur.actif.is_(True))
            .options(joinedload(Medecin.utilisateur), selectinload(Medecin.specialites), selectinload(Medecin.horaires))
        )
        return self.session.scalar(requete)

    def periodes_occupees(
        self, medecin_id: int, debut: datetime, fin: datetime, ignorer_rendez_vous_id: int | None = None
    ) -> list[tuple[datetime, datetime]]:
        """Rendez-vous actifs (RG05) et périodes bloquées (BF16) qui touchent [debut, fin[.

        `ignorer_rendez_vous_id` : rendez-vous en cours de déplacement (US16), dont le créneau va être libéré.
        """
        requete = select(RendezVous).where(
            RendezVous.medecin_id == medecin_id,
            RendezVous.actif.is_(True),
            RendezVous.date_heure >= debut - DUREE_MAXIMALE_RENDEZ_VOUS,
            RendezVous.date_heure < fin,
        )
        if ignorer_rendez_vous_id is not None:
            requete = requete.where(RendezVous.id != ignorer_rendez_vous_id)
        rendez_vous = self.session.scalars(requete)
        indisponibilites = self.session.scalars(
            select(Indisponibilite).where(
                Indisponibilite.medecin_id == medecin_id,
                Indisponibilite.debut < fin,
                Indisponibilite.fin > debut,
            )
        )
        periodes = [(r.date_heure, r.date_heure + timedelta(minutes=r.duree_minutes)) for r in rendez_vous]
        periodes += [(i.debut, i.fin) for i in indisponibilites]
        return periodes
