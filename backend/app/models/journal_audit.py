from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ActionAudit
from app.models.mixins import MAINTENANT, colonne_enum
from app.models.rendez_vous import RendezVous
from app.models.utilisateur import Utilisateur


class JournalAudit(Base):
    """Trace de chaque création, modification et annulation de rendez-vous (BNF13)."""

    __tablename__ = "journal_audit"

    id: Mapped[int] = mapped_column(primary_key=True)
    action: Mapped[ActionAudit] = mapped_column(colonne_enum(ActionAudit, "action_audit"))
    rendez_vous_id: Mapped[int] = mapped_column(ForeignKey("rendez_vous.id", ondelete="RESTRICT"), index=True)
    auteur_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id", ondelete="RESTRICT"), index=True)
    date_heure: Mapped[datetime] = mapped_column(DateTime, server_default=MAINTENANT)
    ancienne_valeur: Mapped[dict | None] = mapped_column(JSON)
    nouvelle_valeur: Mapped[dict | None] = mapped_column(JSON)

    rendez_vous: Mapped[RendezVous] = relationship(back_populates="journal")
    auteur: Mapped[Utilisateur] = relationship()
