"""Recherche d'un patient et fiche patient pour le secrétariat (US24, BF16)."""

from datetime import datetime, timedelta

from pydantic import BaseModel, Field, field_validator

from app.models import Patient, RendezVous, StatutRendezVous
from app.schemas.commun import AdresseEmail, NomPersonne, Telephone
from app.schemas.rendez_vous import LIBELLES_STATUT


class PatientTrouve(BaseModel):
    id: int  # identifiant de la fiche patient
    prenom: str
    nom: str
    email: str
    telephone: str | None
    actif: bool
    compte_en_ligne: bool  # faux pour une fiche créée par le secrétariat, pas encore activée par le patient (US22)
    prochain_rendez_vous: datetime | None

    @classmethod
    def depuis(cls, patient: Patient, prochain: datetime | None = None) -> "PatientTrouve":
        compte = patient.utilisateur
        return cls(
            id=patient.id,
            prenom=compte.prenom,
            nom=compte.nom,
            email=compte.email,
            telephone=compte.telephone,
            actif=compte.actif,
            compte_en_ligne=compte.a_un_mot_de_passe,
            prochain_rendez_vous=prochain,
        )


class RendezVousDuPatient(BaseModel):
    id: int
    medecin: str
    specialites: list[str]
    debut: datetime
    fin: datetime
    motif: str  # visible du secrétariat (BNF05)
    statut: StatutRendezVous
    statut_libelle: str

    @classmethod
    def depuis(cls, rendez_vous: RendezVous) -> "RendezVousDuPatient":
        medecin = rendez_vous.medecin
        return cls(
            id=rendez_vous.id,
            medecin=f"Dr {medecin.utilisateur.prenom} {medecin.utilisateur.nom}",
            specialites=sorted(s.nom for s in medecin.specialites),
            debut=rendez_vous.date_heure,
            fin=rendez_vous.date_heure + timedelta(minutes=rendez_vous.duree_minutes),
            motif=rendez_vous.motif,
            statut=rendez_vous.statut,
            statut_libelle=LIBELLES_STATUT[rendez_vous.statut],
        )


class FichePatient(PatientTrouve):
    inscrit_le: datetime | None
    a_venir: list[RendezVousDuPatient]  # du plus proche au plus lointain
    historique: list[RendezVousDuPatient]  # du plus récent au plus ancien : terminés, absents, annulés


class NouveauPatient(BaseModel):
    """Fiche créée par le secrétariat pour un patient qui appelle (US22) : sans mot de passe."""

    prenom: NomPersonne
    nom: NomPersonne
    email: AdresseEmail
    telephone: Telephone
    consentement: bool = Field(description="Accord du patient, au téléphone, pour le traitement de ses données (09-08)")

    @field_validator("consentement")
    @classmethod
    def consentement_obligatoire(cls, valeur: bool) -> bool:
        if not valeur:
            raise ValueError("Le patient doit accepter le traitement de ses données personnelles (loi 09-08).")
        return valeur
