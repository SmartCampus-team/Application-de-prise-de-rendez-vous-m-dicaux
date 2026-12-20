"""Configuration de l'API, lue dans les variables d'environnement et le fichier backend/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DOSSIER_BACKEND = Path(__file__).resolve().parents[2]
CLE_DE_DEVELOPPEMENT = "cle-de-developpement-a-remplacer-en-demonstration"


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
    jwt_cle_secrete: str = CLE_DE_DEVELOPPEMENT
    jwt_duree_minutes: int = 120

    # Coordonnées de la clinique affichées aux patients (US12) : valeurs fictives de démonstration
    clinique_nom: str = "Clinique Atlas"
    clinique_adresse: str = "10 avenue des Facultés, Khouribga"
    clinique_telephone: str = "05 00 00 00 00"

    @field_validator("cors_origines")
    @classmethod
    def verifier_cors_origines(cls, valeur: str) -> str:
        """T10 : CORS limité aux adresses exactes du site ; « * » (n'importe quel site) est refusé."""
        for origine in (o.strip() for o in valeur.split(",") if o.strip()):
            if "*" in origine or not origine.startswith(("http://", "https://")) or origine.endswith("/"):
                raise ValueError(
                    f"CORS_ORIGINES : « {origine} » n'est pas une adresse de site exacte "
                    "(exemple : http://localhost:5173, sans / final et sans *)."
                )
        return valeur

    @model_validator(mode="after")
    def verifier_la_demonstration(self) -> "Settings":
        """T13 : en démonstration, des jetons signés avec la clé publique du dépôt seraient falsifiables."""
        if self.environnement == "demo" and (
            self.jwt_cle_secrete == CLE_DE_DEVELOPPEMENT or len(self.jwt_cle_secrete) < 32
        ):
            raise ValueError(
                "JWT_CLE_SECRETE : en démonstration, une clé propre d'au moins 32 caractères est obligatoire "
                '(python -c "import secrets; print(secrets.token_urlsafe(48))").'
            )
        return self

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
