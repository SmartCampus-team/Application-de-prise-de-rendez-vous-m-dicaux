from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import JournalAudit, Medecin, Patient, RendezVous, Utilisateur


def _avec_personnes():
    """Charge en une fois le patient et le médecin d'un rendez-vous (évite une requête par ligne)."""
    return (
        joinedload(RendezVous.patient).joinedload(Patient.utilisateur),
        joinedload(RendezVous.medecin).options(joinedload(Medecin.utilisateur), selectinload(Medecin.specialites)),
    )


class JournalRepository:
    """Lectures du journal d'audit pour le secrétariat (T11)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def dernieres_actions(self, limite: int) -> list[JournalAudit]:
        requete = (
            select(JournalAudit)
            .options(
                joinedload(JournalAudit.auteur).joinedload(Utilisateur.role),
                joinedload(JournalAudit.rendez_vous).options(*_avec_personnes()),
            )
            .order_by(JournalAudit.date_heure.desc(), JournalAudit.id.desc())
            .limit(limite)
        )
        return list(self.session.scalars(requete).unique())

    def rendez_vous_avec_journal(self, rendez_vous_id: int) -> RendezVous | None:
        requete = (
            select(RendezVous)
            .where(RendezVous.id == rendez_vous_id)
            .options(
                *_avec_personnes(),
                selectinload(RendezVous.journal).joinedload(JournalAudit.auteur).joinedload(Utilisateur.role),
            )
        )
        return self.session.scalar(requete)
