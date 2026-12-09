from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.models import CodeRole, Utilisateur
from app.schemas.commun import AdresseEmail


class DemandeConnexion(BaseModel):
    email: AdresseEmail
    mot_de_passe: str = Field(min_length=1, max_length=128)


class UtilisateurConnecte(BaseModel):
    """Ce que le site sait de la personne connectée."""

    id: int
    email: str
    prenom: str
    nom: str
    role: CodeRole

    @classmethod
    def depuis(cls, utilisateur: Utilisateur) -> "UtilisateurConnecte":
        return cls(
            id=utilisateur.id,
            email=utilisateur.email,
            prenom=utilisateur.prenom,
            nom=utilisateur.nom,
            role=utilisateur.role.code,
        )


class ReponseJeton(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expire_le: datetime
    utilisateur: UtilisateurConnecte
