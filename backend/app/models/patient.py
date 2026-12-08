from datetime import datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.utilisateur import Utilisateur


class Patient(Base):
    """Fiche patient, liée à un compte utilisateur de rôle « patient »."""

    __tablename__ = "patient"

    id: Mapped[int] = mapped_column(primary_key=True)
    utilisateur_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id", ondelete="CASCADE"), unique=True)
    # BNF04 (loi 09-08) : date à laquelle le patient a accepté le traitement de ses données
    consentement_donnees_le: Mapped[datetime | None] = mapped_column(DateTime)

    utilisateur: Mapped[Utilisateur] = relationship(back_populates="patient")
    rendez_vous: Mapped[list["RendezVous"]] = relationship(back_populates="patient")  # noqa: F821
