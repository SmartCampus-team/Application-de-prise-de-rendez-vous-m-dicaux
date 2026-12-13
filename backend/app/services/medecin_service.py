import unicodedata

from app.models import Medecin
from app.repositories.medecin_repository import MedecinRepository
from app.repositories.specialite_repository import SpecialiteRepository
from app.schemas.medecin import MedecinResume, SpecialiteResume


def normaliser(texte: str) -> str:
    """« Élise  BENALI » → « elise benali » : sans accents, sans majuscules, espaces simplifiés."""
    sans_accents = "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))
    return " ".join(sans_accents.casefold().split())


def correspond(medecin: Medecin, recherche: str) -> bool:
    """Vrai si la recherche est une partie du nom, écrit « Dr Prénom Nom », « Dr Nom » ou « Nom Prénom »."""
    compte = medecin.utilisateur
    formes = (f"dr {compte.prenom} {compte.nom}", f"dr {compte.nom}", f"{compte.nom} {compte.prenom}")
    cherche = normaliser(recherche)
    return any(cherche in normaliser(forme) for forme in formes)


class MedecinService:
    """Consultation des médecins par les patients (BF04)."""

    def __init__(self, medecins: MedecinRepository, specialites: SpecialiteRepository) -> None:
        self.medecins = medecins
        self.specialites = specialites

    def lister(self, specialite: str | None = None, recherche: str | None = None) -> list[MedecinResume]:
        medecins = self.medecins.lister_actifs(specialite)
        if recherche:
            # Filtre fait ici et non en SQL : ignorer les accents ne s'écrit pas de la même façon
            # sous SQLite et MySQL. La clinique compte quelques dizaines de médecins au plus.
            medecins = [m for m in medecins if correspond(m, recherche)]
        return [MedecinResume.depuis(m) for m in medecins]

    def lister_specialites(self) -> list[SpecialiteResume]:
        return [SpecialiteResume.depuis(s) for s in self.specialites.lister_actives()]
