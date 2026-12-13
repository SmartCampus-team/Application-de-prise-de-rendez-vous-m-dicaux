from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, ValidationInfo, field_validator

from app.schemas.commun import AdresseEmail, Telephone

Texte = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class DemandeInscription(BaseModel):
    """Formulaire « Créer un compte » (écran 03)."""

    prenom: Texte
    nom: Texte
    email: AdresseEmail
    telephone: Telephone
    mot_de_passe: str = Field(min_length=8, max_length=72, description="8 caractères minimum")
    confirmation_mot_de_passe: str
    consentement: bool = Field(description="Accord pour le traitement des données personnelles (loi 09-08)")

    @field_validator("mot_de_passe")
    @classmethod
    def longueur_en_octets(cls, valeur: str) -> str:
        if len(valeur.encode("utf-8")) > 72:  # limite de bcrypt
            raise ValueError("Le mot de passe est trop long (72 octets maximum).")
        return valeur

    @field_validator("confirmation_mot_de_passe")
    @classmethod
    def identique_au_mot_de_passe(cls, valeur: str, info: ValidationInfo) -> str:
        if "mot_de_passe" in info.data and valeur != info.data["mot_de_passe"]:
            raise ValueError("Les deux mots de passe ne sont pas identiques.")
        return valeur

    @field_validator("consentement")
    @classmethod
    def consentement_obligatoire(cls, valeur: bool) -> bool:
        if not valeur:
            raise ValueError("Vous devez accepter le traitement de vos données personnelles pour créer un compte.")
        return valeur
