from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.models import CodeRole, Utilisateur
from app.schemas.commun import AdresseEmail, NomPersonne, Telephone

LIBELLES_ROLE = {
    CodeRole.PATIENT: "Patient",
    CodeRole.MEDECIN: "Médecin",
    CodeRole.SECRETAIRE: "Secrétaire",
    CodeRole.ADMIN: "Administrateur",
}

# Seuls ces comptes se créent ici : un patient s'inscrit lui-même (US01), un médecin s'ajoute avec sa fiche (US26).
RoleDuPersonnel = Literal["secretaire", "admin"]


class CompteAdmin(BaseModel):
    id: int
    prenom: str
    nom: str
    email: str
    telephone: str | None
    role: CodeRole
    role_libelle: str
    actif: bool
    cree_le: datetime | None

    @classmethod
    def depuis(cls, compte: Utilisateur) -> "CompteAdmin":
        return cls(
            id=compte.id,
            prenom=compte.prenom,
            nom=compte.nom,
            email=compte.email,
            telephone=compte.telephone,
            role=compte.role.code,
            role_libelle=LIBELLES_ROLE[compte.role.code],
            actif=compte.actif,
            cree_le=compte.cree_le,
        )


class NouveauCompte(BaseModel):
    prenom: NomPersonne
    nom: NomPersonne
    email: AdresseEmail
    telephone: Telephone | None = None
    role: RoleDuPersonnel


class ModificationCompte(BaseModel):
    """Champs à changer ; un champ absent n'est pas modifié. actif=false désactive le compte."""

    role: RoleDuPersonnel | None = None
    actif: bool | None = None


class MotDePasseProvisoire(BaseModel):
    """Montré une seule fois, à communiquer à la personne (RG02)."""

    mot_de_passe_provisoire: str


class CompteCree(CompteAdmin, MotDePasseProvisoire):
    pass
