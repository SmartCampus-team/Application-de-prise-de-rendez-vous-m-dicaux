from typing import Literal

from pydantic import BaseModel, Field


class EtatSante(BaseModel):
    """Réponse de GET /sante."""

    statut: Literal["ok", "degrade"] = Field(description="« degrade » si la base de données ne répond pas")
    version: str = Field(examples=["0.1.0"])
    environnement: str = Field(examples=["local"])
    base_de_donnees: Literal["ok", "indisponible"]
