from datetime import time

from pydantic import BaseModel, Field, model_validator

from app.models import Medecin

NOMS_JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]


class PlageHoraire(BaseModel):
    jour_semaine: int = Field(ge=0, le=6, description="0 = lundi … 6 = dimanche")
    heure_debut: time
    heure_fin: time

    @model_validator(mode="after")
    def debut_avant_fin(self) -> "PlageHoraire":
        if self.heure_debut >= self.heure_fin:
            raise ValueError(f"{NOMS_JOURS[self.jour_semaine]} : la fin doit être après le début.")
        return self


class MiseAJourHoraires(BaseModel):
    """Nouveaux horaires hebdomadaires : remplacent entièrement les précédents (BF15)."""

    duree_creneau_minutes: int = Field(ge=10, le=120, multiple_of=5, description="RG04 : 30 min par défaut")
    plages: list[PlageHoraire] = Field(max_length=50)

    @model_validator(mode="after")
    def sans_chevauchement(self) -> "MiseAJourHoraires":
        for jour in range(7):
            plages = sorted((p for p in self.plages if p.jour_semaine == jour), key=lambda p: p.heure_debut)
            for avant, apres in zip(plages, plages[1:]):
                if apres.heure_debut < avant.heure_fin:
                    raise ValueError(
                        f"{NOMS_JOURS[jour]} : les plages {avant.heure_debut:%H:%M}–{avant.heure_fin:%H:%M} "
                        f"et {apres.heure_debut:%H:%M}–{apres.heure_fin:%H:%M} se chevauchent."
                    )
        return self


class HorairesMedecin(BaseModel):
    medecin_id: int
    nom_affiche: str
    duree_creneau_minutes: int
    plages: list[PlageHoraire]

    @classmethod
    def depuis(cls, medecin: Medecin) -> "HorairesMedecin":
        plages = sorted(medecin.horaires, key=lambda h: (h.jour_semaine, h.heure_debut))
        return cls(
            medecin_id=medecin.id,
            nom_affiche=f"Dr {medecin.utilisateur.prenom} {medecin.utilisateur.nom}",
            duree_creneau_minutes=medecin.duree_creneau_minutes,
            plages=[PlageHoraire(jour_semaine=h.jour_semaine, heure_debut=h.heure_debut, heure_fin=h.heure_fin) for h in plages],
        )


class MedecinGere(BaseModel):
    """Médecin dont la personne connectée peut gérer les horaires."""

    id: int
    nom_affiche: str
