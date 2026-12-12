from typing import Annotated

from pydantic import BaseModel, StringConstraints

NomSpecialite = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]


class SpecialiteAdmin(BaseModel):
    id: int
    nom: str
    slug: str
    active: bool
    nb_medecins: int


class NouvelleSpecialite(BaseModel):
    nom: NomSpecialite


class ModificationSpecialite(BaseModel):
    """Champs à changer ; un champ absent n'est pas modifié."""

    nom: NomSpecialite | None = None
    active: bool | None = None
