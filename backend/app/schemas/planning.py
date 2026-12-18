"""Planning du secrétariat (US21) : la journée de tous les médecins, une colonne par médecin."""

from datetime import date

from pydantic import BaseModel

from app.schemas.agenda import EntreeAgenda, PlageJour


class ColonnePlanning(BaseModel):
    medecin_id: int
    medecin: str
    specialites: list[str]
    duree_creneau_minutes: int
    consultation: bool
    plages: list[PlageJour]
    entrees: list[EntreeAgenda]


class CompteursPlanning(BaseModel):
    rendez_vous: int
    creneaux_libres: int  # libres et encore à venir
    annulations: int


class Planning(BaseModel):
    date: date
    aujourdhui: date
    compteurs: CompteursPlanning
    medecins: list[ColonnePlanning]
