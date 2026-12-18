"""Rendez-vous vus par le patient : demande de réservation (US10) et rendez-vous renvoyé par l'API."""

from datetime import datetime, timedelta
from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field

from app.models import RendezVous, StatutRendezVous
from app.services.creneaux_service import FUSEAU_CLINIQUE
from app.services.regles import modifiable_en_ligne

LIBELLES_STATUT = {
    StatutRendezVous.A_VENIR: "À venir",
    StatutRendezVous.TERMINE: "Terminé",
    StatutRendezVous.ANNULE: "Annulé",
    StatutRendezVous.ABSENT: "Absent",
}


def _valider_motif(valeur: str) -> str:
    valeur = valeur.strip()
    if not valeur:
        raise ValueError("Indiquez le motif de la consultation.")
    if len(valeur) > 200:
        raise ValueError("Le motif ne doit pas dépasser 200 caractères.")
    return valeur


# Texte libre : renvoyé tel quel en JSON et affiché comme du texte par le site (T10)
Motif = Annotated[str, AfterValidator(_valider_motif)]


def _vers_heure_de_la_clinique(debut: datetime) -> datetime:
    """Une heure avec fuseau est ramenée à l'heure de la clinique, comme les créneaux renvoyés par l'API."""
    if debut.tzinfo is not None:
        debut = debut.astimezone(FUSEAU_CLINIQUE).replace(tzinfo=None)
    return debut


HeureClinique = Annotated[datetime, AfterValidator(_vers_heure_de_la_clinique)]


class DemandeReservation(BaseModel):
    """Écran 07 « Récapitulatif » : le créneau choisi et le motif."""

    medecin_id: int = Field(gt=0)
    debut: HeureClinique = Field(description="Début du créneau, heure de la clinique, par exemple 2026-12-15T09:00:00")
    motif: Motif = Field(description="Obligatoire, 200 caractères au maximum")


class DemandeNouveauCreneau(BaseModel):
    """US16 : nouveau créneau chez le même médecin."""

    debut: HeureClinique = Field(description="Début du nouveau créneau, heure de la clinique")


class RendezVousLu(BaseModel):
    id: int
    medecin_id: int
    medecin: str
    specialites: list[str]
    debut: datetime
    fin: datetime
    duree_minutes: int
    motif: str
    statut: StatutRendezVous
    statut_libelle: str
    modifiable: bool = Field(description="RG08 : modification et annulation en ligne possibles (plus de 3 heures avant)")

    @classmethod
    def depuis(cls, rendez_vous: RendezVous, maintenant: datetime) -> "RendezVousLu":
        compte = rendez_vous.medecin.utilisateur
        return cls(
            id=rendez_vous.id,
            medecin_id=rendez_vous.medecin_id,
            medecin=f"Dr {compte.prenom} {compte.nom}",
            specialites=[s.nom for s in sorted(rendez_vous.medecin.specialites, key=lambda s: s.nom)],
            debut=rendez_vous.date_heure,
            fin=rendez_vous.date_heure + timedelta(minutes=rendez_vous.duree_minutes),
            duree_minutes=rendez_vous.duree_minutes,
            motif=rendez_vous.motif,
            statut=rendez_vous.statut,
            statut_libelle=LIBELLES_STATUT[rendez_vous.statut],
            modifiable=modifiable_en_ligne(rendez_vous, maintenant),
        )
