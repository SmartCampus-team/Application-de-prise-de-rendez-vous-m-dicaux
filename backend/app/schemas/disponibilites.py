from datetime import date, datetime

from pydantic import BaseModel

from app.models import Medecin
from app.schemas.medecin import MedecinResume


class MedecinDetail(MedecinResume):
    """Fiche du médecin (écran 06) : en plus du résumé, ses jours de consultation et sa durée de créneau."""

    duree_creneau_minutes: int
    jours_consultation: list[int]  # 0 = lundi … 6 = dimanche

    @classmethod
    def depuis(cls, medecin: Medecin) -> "MedecinDetail":
        return cls(
            **MedecinResume.depuis(medecin).model_dump(),
            duree_creneau_minutes=medecin.duree_creneau_minutes,
            jours_consultation=sorted({h.jour_semaine for h in medecin.horaires}),
        )


class CreneauLibre(BaseModel):
    debut: datetime
    fin: datetime


class DisponibilitesJour(BaseModel):
    """Créneaux libres d'un jour, et de quoi construire le sélecteur de jour."""

    medecin_id: int
    date: date
    duree_minutes: int
    creneaux: list[CreneauLibre]
    prochain_jour_disponible: date | None  # raccourci affiché quand le jour est complet ou fermé
    aujourdhui: date
    dernier_jour_reservable: date  # RG07 : 2 mois
