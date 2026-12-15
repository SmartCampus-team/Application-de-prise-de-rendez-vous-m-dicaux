"""Configuration de l'API, lue dans les variables d'environnement et le fichier backend/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DOSSIER_BACKEND = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=DOSSIER_BACKEND / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    nom_application: str = "Atlas Santé API"
    version: str = "0.1.0"
    # local (poste du développeur), test (pytest) ou demo (environnement de démonstration)
    environnement: str = "local"

    # SQLite en local ; MySQL pour la démo, par exemple :
    # mysql+pymysql://atlas:motdepasse@localhost:3306/atlas_sante?charset=utf8mb4
    database_url: str = f"sqlite:///{(DOSSIER_BACKEND / 'atlas_sante.db').as_posix()}"

    # Adresses du site autorisées à appeler l'API, séparées par des virgules
    cors_origines: str = "http://localhost:5173"

    # Jetons de connexion (JWT) : changer la clé en démonstration, au moins 32 caractères
    jwt_cle_secrete: str = "cle-de-developpement-a-remplacer-en-demonstration"
    jwt_duree_minutes: int = 120

    # Coordonnées de la clinique affichées aux patients (US12) : valeurs fictives de démonstration
    clinique_nom: str = "Clinique Atlas"
    clinique_adresse: str = "10 avenue des Facultés, Khouribga"
    clinique_telephone: str = "05 00 00 00 00"

    @property
    def liste_cors_origines(self) -> list[str]:
        return [origine.strip() for origine in self.cors_origines.split(",") if origine.strip()]

    @property
    def est_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
