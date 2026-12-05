from app.core.config import Settings
from app.repositories.sante_repository import SanteRepository
from app.schemas.sante import EtatSante


class SanteService:
    """Assemble l'état de l'API à partir de la configuration et de la base de données."""

    def __init__(self, repository: SanteRepository, settings: Settings) -> None:
        self.repository = repository
        self.settings = settings

    def etat(self) -> EtatSante:
        base_ok = self.repository.base_disponible()
        return EtatSante(
            statut="ok" if base_ok else "degrade",
            version=self.settings.version,
            environnement=self.settings.environnement,
            base_de_donnees="ok" if base_ok else "indisponible",
        )
