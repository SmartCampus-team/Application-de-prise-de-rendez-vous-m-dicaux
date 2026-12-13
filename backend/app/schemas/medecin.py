from pydantic import BaseModel

from app.models import Medecin, Specialite


class SpecialiteResume(BaseModel):
    id: int
    nom: str
    slug: str

    @classmethod
    def depuis(cls, specialite: Specialite) -> "SpecialiteResume":
        return cls(id=specialite.id, nom=specialite.nom, slug=specialite.slug)


class MedecinResume(BaseModel):
    """Un médecin tel qu'il apparaît dans la liste et sur les cartes (BF04)."""

    id: int
    prenom: str
    nom: str
    nom_affiche: str
    initiales: str
    presentation: str | None
    photo_url: str | None
    specialites: list[SpecialiteResume]
    reservable: bool  # RG03 : un médecin sans horaires n'est pas réservable

    @classmethod
    def depuis(cls, medecin: Medecin) -> "MedecinResume":
        compte = medecin.utilisateur
        return cls(
            id=medecin.id,
            prenom=compte.prenom,
            nom=compte.nom,
            nom_affiche=f"Dr {compte.prenom} {compte.nom}",
            initiales=f"{compte.prenom[:1]}{compte.nom[:1]}".upper(),
            presentation=medecin.presentation,
            photo_url=medecin.photo_url,
            specialites=[SpecialiteResume.depuis(s) for s in medecin.specialites if s.active],
            reservable=bool(medecin.horaires),
        )
