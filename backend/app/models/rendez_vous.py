from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.database import Base
from app.models.enums import StatutRendezVous
from app.models.medecin import Medecin
from app.models.mixins import Horodatage, colonne_enum
from app.models.patient import Patient
from app.models.utilisateur import Utilisateur


class RendezVous(Horodatage, Base):
    """Rendez-vous d'un patient chez un médecin.

    Règle centrale (RG05, BNF06) : un créneau n'appartient qu'à un seul rendez-vous actif.
    La base le garantit elle-même, même si deux patients valident au même instant :
    - `actif` vaut 1 tant que le rendez-vous n'est pas annulé, NULL une fois annulé ;
    - la contrainte UNIQUE (medecin_id, date_heure, actif) interdit deux rendez-vous actifs
      sur le même créneau, mais autorise plusieurs rendez-vous annulés (NULL ≠ NULL en SQL).
    Un rendez-vous n'est jamais supprimé : il passe au statut « annule » (RG12).
    """

    __tablename__ = "rendez_vous"
    __table_args__ = (
        UniqueConstraint("medecin_id", "date_heure", "actif", name="uq_rendez_vous_creneau_actif"),
        CheckConstraint(
            "(statut = 'annule' AND actif IS NULL) OR (statut <> 'annule' AND actif = 1)",
            name="actif_selon_statut",
        ),
        CheckConstraint("duree_minutes > 0", name="duree_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id", ondelete="RESTRICT"), index=True)
    medecin_id: Mapped[int] = mapped_column(ForeignKey("medecin.id", ondelete="RESTRICT"), index=True)
    date_heure: Mapped[datetime] = mapped_column(DateTime)  # début du créneau, heure locale de la clinique
    duree_minutes: Mapped[int] = mapped_column(Integer)  # durée du créneau au moment de la réservation
    motif: Mapped[str] = mapped_column(String(200))
    statut: Mapped[StatutRendezVous] = mapped_column(
        colonne_enum(StatutRendezVous, "statut_rendez_vous"),
        default=StatutRendezVous.A_VENIR,
        server_default=StatutRendezVous.A_VENIR.value,
    )
    actif: Mapped[bool | None] = mapped_column(Boolean, default=True, server_default="1")
    # BNF13 : qui a créé le rendez-vous (le patient lui-même ou la secrétaire)
    cree_par_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id", ondelete="RESTRICT"))

    patient: Mapped[Patient] = relationship(back_populates="rendez_vous")
    medecin: Mapped[Medecin] = relationship(back_populates="rendez_vous")
    cree_par: Mapped[Utilisateur] = relationship()
    journal: Mapped[list["JournalAudit"]] = relationship(back_populates="rendez_vous")  # noqa: F821

    @validates("statut")
    def synchroniser_actif(self, _cle: str, statut: StatutRendezVous) -> StatutRendezVous:
        """Tient `actif` à jour : NULL dès que le rendez-vous est annulé, ce qui libère le créneau."""
        self.actif = None if statut == StatutRendezVous.ANNULE else True
        return statut
