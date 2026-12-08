from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, func, text
from sqlalchemy.orm import Mapped, mapped_column


MAINTENANT = text("CURRENT_TIMESTAMP")


class Horodatage:
    """Ajoute les colonnes cree_le et modifie_le, remplies par la base."""

    # CURRENT_TIMESTAMP s'écrit de la même façon sous SQLite et MySQL
    cree_le: Mapped[datetime] = mapped_column(DateTime, server_default=MAINTENANT)
    modifie_le: Mapped[datetime] = mapped_column(DateTime, server_default=MAINTENANT, onupdate=func.now())


def colonne_enum(classe: type[StrEnum], nom: str) -> Enum:
    """Énumération stockée en VARCHAR avec une contrainte CHECK : identique sous SQLite et MySQL."""
    return Enum(
        classe,
        name=nom,
        native_enum=False,
        create_constraint=True,
        length=20,
        values_callable=lambda membres: [membre.value for membre in membres],
        validate_strings=True,
    )
