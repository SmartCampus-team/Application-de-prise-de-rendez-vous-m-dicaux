"""Calcul des créneaux libres d'un médecin (US09, BF06).

Règles appliquées :
- RG04 : créneaux découpés dans les horaires du médecin selon SA durée de créneau ;
- RG05 : un créneau déjà pris par un rendez-vous actif n'est pas proposé ;
- RG07 : ni créneau passé, ni à moins de 4 heures, ni au-delà de 2 mois (horizon retenu par l'équipe) ;
- BF16 : les périodes bloquées par le médecin sont exclues.
Toutes les heures sont celles de la clinique (fuseau Africa/Casablanca), sans fuseau stocké.
"""

import calendar
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.models import Medecin
from app.repositories.disponibilites_repository import DisponibilitesRepository

FUSEAU_CLINIQUE = ZoneInfo("Africa/Casablanca")
DELAI_MINIMUM = timedelta(hours=4)  # RG07, réservation en ligne
DELAI_SECRETARIAT = timedelta(0)  # le secrétariat réserve ou déplace jusqu'au début du créneau (US22, US23)
HORIZON_MOIS = 2  # RG07 : 2 mois


def maintenant_clinique() -> datetime:
    return datetime.now(FUSEAU_CLINIQUE).replace(tzinfo=None, microsecond=0)


def ajouter_mois(moment: datetime, mois: int) -> datetime:
    """Même jour, `mois` mois plus tard ; ramené au dernier jour du mois s'il n'existe pas (31 → 28/30)."""
    annee, rang = divmod(moment.month - 1 + mois, 12)
    annee, mois_cible = moment.year + annee, rang + 1
    jour = min(moment.day, calendar.monthrange(annee, mois_cible)[1])
    return moment.replace(year=annee, month=mois_cible, day=jour)


@dataclass(frozen=True)
class Creneau:
    debut: datetime
    fin: datetime


class CreneauxService:
    def __init__(
        self,
        repository: DisponibilitesRepository,
        horloge: Callable[[], datetime] = maintenant_clinique,
        delai_minimum: timedelta = DELAI_MINIMUM,
    ) -> None:
        self.repository = repository
        self.horloge = horloge
        self.delai_minimum = delai_minimum

    def bornes(self) -> tuple[datetime, datetime]:
        """Premier et dernier début de créneau réservables à cet instant (RG07)."""
        maintenant = self.horloge()
        return maintenant + self.delai_minimum, ajouter_mois(maintenant, HORIZON_MOIS)

    def creneaux_du_jour(self, medecin: Medecin, jour: date, ignorer_rendez_vous_id: int | None = None) -> list[Creneau]:
        debut_jour = datetime.combine(jour, time.min)
        occupees = self.repository.periodes_occupees(
            medecin.id, debut_jour, debut_jour + timedelta(days=1), ignorer_rendez_vous_id
        )
        return self._creneaux_libres(medecin, jour, occupees)

    def creneaux_prevus(self, medecin: Medecin, jour: date) -> list[Creneau]:
        """Créneaux du jour d'après les horaires et RG07, qu'ils soient pris ou non (contrôle de la réservation)."""
        return self._creneaux_libres(medecin, jour, occupees=[])

    def prochain_jour_disponible(self, medecin: Medecin, apres: date) -> date | None:
        """Premier jour après `apres` qui a au moins un créneau libre, dans l'horizon de 2 mois."""
        jours_de_consultation = {h.jour_semaine for h in medecin.horaires}
        if not jours_de_consultation:
            return None
        _, dernier = self.bornes()
        debut = datetime.combine(apres + timedelta(days=1), time.min)
        if debut > dernier:
            return None
        occupees = self.repository.periodes_occupees(medecin.id, debut, dernier + timedelta(days=1))
        jour = debut.date()
        while jour <= dernier.date():
            if jour.weekday() in jours_de_consultation and self._creneaux_libres(medecin, jour, occupees):
                return jour
            jour += timedelta(days=1)
        return None

    def _creneaux_libres(self, medecin: Medecin, jour: date, occupees: list[tuple[datetime, datetime]]) -> list[Creneau]:
        premier, dernier = self.bornes()
        duree = timedelta(minutes=medecin.duree_creneau_minutes)
        libres = []
        for horaire in sorted(medecin.horaires, key=lambda h: h.heure_debut):
            if horaire.jour_semaine != jour.weekday():
                continue
            debut = datetime.combine(jour, horaire.heure_debut)
            fin_plage = datetime.combine(jour, horaire.heure_fin)
            while debut + duree <= fin_plage:
                creneau = Creneau(debut, debut + duree)
                chevauche = any(o_debut < creneau.fin and o_fin > creneau.debut for o_debut, o_fin in occupees)
                if premier <= creneau.debut <= dernier and not chevauche:
                    libres.append(creneau)
                debut += duree
        return libres
