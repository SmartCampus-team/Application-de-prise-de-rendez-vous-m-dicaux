from app.repositories.medecin_repository import MedecinRepository
from app.repositories.specialite_repository import SpecialiteRepository
from app.schemas.medecin import MedecinResume, SpecialiteResume


class MedecinService:
    """Consultation des médecins par les patients (BF04)."""

    def __init__(self, medecins: MedecinRepository, specialites: SpecialiteRepository) -> None:
        self.medecins = medecins
        self.specialites = specialites

    def lister(self, specialite: str | None = None) -> list[MedecinResume]:
        return [MedecinResume.depuis(m) for m in self.medecins.lister_actifs(specialite)]

    def lister_specialites(self) -> list[SpecialiteResume]:
        return [SpecialiteResume.depuis(s) for s in self.specialites.lister_actives()]
