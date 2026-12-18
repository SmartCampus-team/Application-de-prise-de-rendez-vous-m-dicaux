"""Journal d'audit des rendez-vous (T11, BNF13) : qui a fait quoi, et quand, sur chaque rendez-vous.

La trace est ajoutée à la transaction du changement qu'elle décrit : la réservation, la modification ou
l'annulation et sa trace sont enregistrées ensemble, ou pas du tout. L'heure est celle de la clinique.
"""

from collections.abc import Callable
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import ActionAudit, JournalAudit, RendezVous, Utilisateur
from app.services.creneaux_service import maintenant_clinique


def instantane(rendez_vous: RendezVous) -> dict:
    """État d'un rendez-vous, gardé dans le journal (ancienne ou nouvelle valeur)."""
    return {
        "medecin_id": rendez_vous.medecin_id,
        "date_heure": rendez_vous.date_heure.isoformat(),
        "duree_minutes": rendez_vous.duree_minutes,
        "motif": rendez_vous.motif,
        "statut": rendez_vous.statut.value,
    }


class JournalService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.horloge = horloge

    def enregistrer(
        self, action: ActionAudit, rendez_vous: RendezVous, auteur: Utilisateur, ancienne: dict | None = None
    ) -> JournalAudit:
        """Ajoute la trace à la transaction en cours ; c'est l'appelant qui la valide (commit)."""
        entree = JournalAudit(
            action=action,
            rendez_vous=rendez_vous,
            auteur_id=auteur.id,
            date_heure=self.horloge(),
            ancienne_valeur=ancienne,
            nouvelle_valeur=instantane(rendez_vous),
        )
        self.session.add(entree)
        return entree

    def annulation(self, rendez_vous: RendezVous, auteur: Utilisateur, avant: dict) -> JournalAudit:
        """US15 : l'annulation, avec l'état du rendez-vous juste avant (ancienne valeur)."""
        return self.enregistrer(ActionAudit.ANNULATION, rendez_vous, auteur, ancienne=avant)

    def modification(self, rendez_vous: RendezVous, auteur: Utilisateur, avant: dict) -> JournalAudit:
        """US16 : le déplacement, avec l'ancien créneau (ancienne valeur) et le nouveau (nouvelle valeur)."""
        return self.enregistrer(ActionAudit.MODIFICATION, rendez_vous, auteur, ancienne=avant)
