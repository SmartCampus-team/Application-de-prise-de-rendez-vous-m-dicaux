from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import CodeRole
from app.models.mixins import Horodatage, colonne_enum


class Role(Base):
    """Rôle d'un compte : patient, médecin, secrétaire ou administrateur (BNF02)."""

    __tablename__ = "role"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[CodeRole] = mapped_column(colonne_enum(CodeRole, "code_role"), unique=True)
    libelle: Mapped[str] = mapped_column(String(50))

    utilisateurs: Mapped[list["Utilisateur"]] = relationship(back_populates="role")


class Utilisateur(Horodatage, Base):
    """Compte de connexion. Un patient ou un médecin a en plus sa fiche dans sa propre table."""

    __tablename__ = "utilisateur"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)  # RG01 : une adresse = un compte
    # BNF01 : bcrypt, jamais en clair. Vide pour une fiche créée par le secrétariat (US22) tant que le patient
    # n'a pas créé son compte en ligne : personne ne peut s'y connecter.
    mot_de_passe_hash: Mapped[str | None] = mapped_column(String(255))
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str | None] = mapped_column(String(20))
    role_id: Mapped[int] = mapped_column(ForeignKey("role.id"), index=True)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")

    role: Mapped[Role] = relationship(back_populates="utilisateurs")
    patient: Mapped["Patient | None"] = relationship(back_populates="utilisateur")  # noqa: F821
    medecin: Mapped["Medecin | None"] = relationship(back_populates="utilisateur")  # noqa: F821

    @property
    def a_un_mot_de_passe(self) -> bool:
        return self.mot_de_passe_hash is not None

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"
