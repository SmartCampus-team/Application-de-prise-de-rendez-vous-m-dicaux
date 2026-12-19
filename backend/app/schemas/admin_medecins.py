from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.models import Medecin
from app.schemas.commun import AdresseEmail, Telephone

Texte = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Presentation = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)]
DureeCreneau = Annotated[int, Field(ge=10, le=120, multiple_of=5)]


class SpecialiteDuMedecin(BaseModel):
    id: int
    nom: str


class MedecinAdmin(BaseModel):
    id: int
    prenom: str
    nom: str
    email: str
    telephone: str | None
    actif: bool
    presentation: str | None
    duree_creneau_minutes: int
    specialites: list[SpecialiteDuMedecin]

    @classmethod
    def depuis(cls, medecin: Medecin) -> "MedecinAdmin":
        compte = medecin.utilisateur
        return cls(
            id=medecin.id,
            prenom=compte.prenom,
            nom=compte.nom,
            email=compte.email,
            telephone=compte.telephone,
            actif=compte.actif,
            presentation=medecin.presentation,
            duree_creneau_minutes=medecin.duree_creneau_minutes,
            specialites=[SpecialiteDuMedecin(id=s.id, nom=s.nom) for s in sorted(medecin.specialites, key=lambda s: s.nom)],
        )


class NouveauMedecin(BaseModel):
    prenom: Texte
    nom: Texte
    email: AdresseEmail
    telephone: Telephone | None = None
    specialite_ids: list[int] = Field(min_length=1, description="RG03 : au moins une spécialité")
    presentation: Presentation | None = None
    duree_creneau_minutes: DureeCreneau = 30


class ModificationMedecin(BaseModel):
    """Champs à changer ; un champ absent n'est pas modifié. actif=false désactive le compte."""

    prenom: Texte | None = None
    nom: Texte | None = None
    email: AdresseEmail | None = None
    telephone: Telephone | None = None
    specialite_ids: list[int] | None = Field(None, min_length=1)
    presentation: Presentation | None = None
    duree_creneau_minutes: DureeCreneau | None = None
    actif: bool | None = None


class MedecinCree(MedecinAdmin):
    """Réponse à la création : le mot de passe provisoire n'est montré qu'une fois (RG02)."""

    mot_de_passe_provisoire: str
