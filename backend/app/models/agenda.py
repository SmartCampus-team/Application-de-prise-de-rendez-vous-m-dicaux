from datetime import datetime, time

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, SmallInteger, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import MotifIndisponibilite
from app.models.medecin import Medecin
from app.models.mixins import Horodatage, colonne_enum


class Horaire(Base):
    """Plage hebdomadaire de consultation d'un médecin (BF15), par exemple lundi 09:00–12:00."""

    __tablename__ = "horaire"
    __table_args__ = (
        CheckConstraint("jour_semaine BETWEEN 0 AND 6", name="jour_semaine_valide"),
        CheckConstraint("heure_debut < heure_fin", name="debut_avant_fin"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    medecin_id: Mapped[int] = mapped_column(ForeignKey("medecin.id", ondelete="CASCADE"), index=True)
    jour_semaine: Mapped[int] = mapped_column(SmallInteger)  # 0 = lundi … 6 = dimanche
    heure_debut: Mapped[time] = mapped_column(Time)
    heure_fin: Mapped[time] = mapped_column(Time)

    medecin: Mapped[Medecin] = relationship(back_populates="horaires")


class Indisponibilite(Horodatage, Base):
    """Période bloquée par un médecin : congés, réunion, formation ou garde (BF16)."""

    __tablename__ = "indisponibilite"
    __table_args__ = (CheckConstraint("debut < fin", name="debut_avant_fin"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    medecin_id: Mapped[int] = mapped_column(ForeignKey("medecin.id", ondelete="CASCADE"), index=True)
    debut: Mapped[datetime] = mapped_column(DateTime)
    fin: Mapped[datetime] = mapped_column(DateTime)
    motif: Mapped[MotifIndisponibilite] = mapped_column(colonne_enum(MotifIndisponibilite, "motif_indisponibilite"))
    commentaire: Mapped[str | None] = mapped_column(String(255))

    medecin: Mapped[Medecin] = relationship(back_populates="indisponibilites")
