from sqlalchemy import Boolean, CheckConstraint, Column, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.utilisateur import Utilisateur

# Association plusieurs-à-plusieurs : un médecin a au moins une spécialité (RG03),
# une spécialité regroupe plusieurs médecins.
medecin_specialite = Table(
    "medecin_specialite",
    Base.metadata,
    Column("medecin_id", ForeignKey("medecin.id", ondelete="CASCADE"), primary_key=True),
    Column("specialite_id", ForeignKey("specialite.id", ondelete="RESTRICT"), primary_key=True),
)


class Specialite(Base):
    """Spécialité médicale proposée en tuile et en filtre sur le site (BF05, BF23)."""

    __tablename__ = "specialite"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)  # utilisé dans l'adresse : ?specialite=cardiologie
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")

    medecins: Mapped[list["Medecin"]] = relationship(secondary=medecin_specialite, back_populates="specialites")


class Medecin(Base):
    """Fiche médecin, liée à un compte utilisateur de rôle « médecin »."""

    __tablename__ = "medecin"
    __table_args__ = (CheckConstraint("duree_creneau_minutes > 0", name="duree_creneau_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    utilisateur_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id", ondelete="CASCADE"), unique=True)
    presentation: Mapped[str | None] = mapped_column(Text)
    photo_url: Mapped[str | None] = mapped_column(String(255))
    # RG04 : durée d'un créneau propre à chaque médecin, 30 minutes par défaut
    duree_creneau_minutes: Mapped[int] = mapped_column(Integer, default=30, server_default="30")

    utilisateur: Mapped[Utilisateur] = relationship(back_populates="medecin")
    specialites: Mapped[list[Specialite]] = relationship(secondary=medecin_specialite, back_populates="medecins")
    horaires: Mapped[list["Horaire"]] = relationship(  # noqa: F821
        back_populates="medecin", cascade="all, delete-orphan"
    )
    indisponibilites: Mapped[list["Indisponibilite"]] = relationship(  # noqa: F821
        back_populates="medecin", cascade="all, delete-orphan"
    )
    rendez_vous: Mapped[list["RendezVous"]] = relationship(back_populates="medecin")  # noqa: F821
