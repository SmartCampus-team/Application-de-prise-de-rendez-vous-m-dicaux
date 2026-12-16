"""Passage automatique des rendez-vous passés à « Terminé » (US14, RG11).

Un rendez-vous « À venir » dont l'heure de fin est passée devient « Terminé ». Un rendez-vous « Absent »
(indiqué par le médecin, US20) ou « Annulé » ne change pas, et aucun rendez-vous n'est supprimé (RG12).
La clôture est faite juste avant chaque lecture des rendez-vous : l'affichage est donc toujours à jour,
sans tâche planifiée à faire tourner sur le serveur.
"""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import RendezVous, StatutRendezVous


def clore_les_rendez_vous_passes(session: Session, maintenant: datetime) -> int:
    """Passe à « Terminé » les rendez-vous finis à cet instant ; renvoie leur nombre."""
    commences = session.scalars(
        select(RendezVous).where(RendezVous.statut == StatutRendezVous.A_VENIR, RendezVous.date_heure < maintenant)
    )
    finis = [r for r in commences if r.date_heure + timedelta(minutes=r.duree_minutes) <= maintenant]
    for rendez_vous in finis:
        rendez_vous.statut = StatutRendezVous.TERMINE
    if finis:
        session.commit()
    return len(finis)
