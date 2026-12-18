"""Agenda d'un médecin (US18), jour par jour : rendez-vous, créneaux libres et périodes bloquées."""

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel

from app.models import MotifIndisponibilite, StatutRendezVous

LIBELLES_MOTIF_INDISPONIBILITE = {
    MotifIndisponibilite.CONGES: "Congés",
    MotifIndisponibilite.REUNION: "Réunion",
    MotifIndisponibilite.FORMATION: "Formation",
    MotifIndisponibilite.GARDE: "Garde",
}


class RendezVousAgenda(BaseModel):
    """Le motif n'est envoyé qu'au médecin concerné et au secrétariat (BNF05)."""

    id: int
    patient: str
    motif: str
    statut: StatutRendezVous
    statut_libelle: str


class PeriodeAgenda(BaseModel):
    motif: MotifIndisponibilite
    motif_libelle: str
    commentaire: str | None


class EntreeAgenda(BaseModel):
    type: Literal["rendez_vous", "libre", "bloque"]
    debut: datetime
    fin: datetime
    passe: bool
    rendez_vous: RendezVousAgenda | None = None
    periode: PeriodeAgenda | None = None


class PlageJour(BaseModel):
    debut: time
    fin: time


class JourAgenda(BaseModel):
    date: date
    consultation: bool
    plages: list[PlageJour]
    entrees: list[EntreeAgenda]


class Agenda(BaseModel):
    medecin_id: int
    medecin: str
    duree_creneau_minutes: int
    debut: date
    fin: date
    aujourdhui: date
    jours: list[JourAgenda]
