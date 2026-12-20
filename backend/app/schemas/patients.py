"""Recherche d'un patient et fiche patient pour le secrétariat (US24, BF16)."""

from datetime import datetime, timedelta

from pydantic import BaseModel

from app.models import Patient, RendezVous, StatutRendezVous
from app.schemas.rendez_vous import LIBELLES_STATUT


class PatientTrouve(BaseModel):
    id: int  # identifiant de la fiche patient
    prenom: str
    nom: str
    email: str
    telephone: str | None
    actif: bool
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
