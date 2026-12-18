"""Agenda d'un médecin, jour par jour (US18), réutilisé par le planning du secrétariat (US21).

Chaque jour est une liste ordonnée d'entrées :
- « rendez_vous » : un rendez-vous non annulé, avec le patient, le motif et le statut ;
- « libre » : un créneau des horaires, découpé selon la durée du médecin (RG04), sans rendez-vous ;
- « bloque » : un créneau qui tombe dans une période bloquée (congés, réunion, formation, garde).
Un créneau recouvert par un rendez-vous n'apparaît pas : le rendez-vous le remplace.
"""

from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models import Indisponibilite, Medecin, RendezVous
from app.repositories.agenda_repository import AgendaRepository
from app.schemas.agenda import (
    LIBELLES_MOTIF_INDISPONIBILITE,
    Agenda,
    EntreeAgenda,
    JourAgenda,
    PeriodeAgenda,
    PlageJour,
    RendezVousAgenda,
)
from app.schemas.rendez_vous import LIBELLES_STATUT
from app.services.cloture_service import clore_les_rendez_vous_passes
from app.services.creneaux_service import maintenant_clinique

DUREE_MAXIMALE = 31  # jours lus en une fois


class PeriodeInvalide(ValueError):
    pass


def lundi_de(jour: date) -> date:
    return jour - timedelta(days=jour.weekday())


def _fin(rendez_vous: RendezVous) -> datetime:
    return rendez_vous.date_heure + timedelta(minutes=rendez_vous.duree_minutes)


def journee(
    medecin: Medecin,
    jour: date,
    rendez_vous: list[RendezVous],
    periodes: list[Indisponibilite],
    maintenant: datetime,
) -> JourAgenda:
    """Les entrées d'un jour, dans l'ordre. `rendez_vous` et `periodes` peuvent couvrir d'autres jours."""
    duree = timedelta(minutes=medecin.duree_creneau_minutes)
    debut_jour = datetime.combine(jour, time.min)
    fin_jour = debut_jour + timedelta(days=1)
    du_jour = [r for r in rendez_vous if debut_jour <= r.date_heure < fin_jour]
    plages = sorted((h for h in medecin.horaires if h.jour_semaine == jour.weekday()), key=lambda h: h.heure_debut)

    entrees = [
        EntreeAgenda(
            type="rendez_vous",
            debut=r.date_heure,
            fin=_fin(r),
            passe=_fin(r) <= maintenant,
            rendez_vous=RendezVousAgenda(
                id=r.id,
                patient=f"{r.patient.utilisateur.prenom} {r.patient.utilisateur.nom}",
                motif=r.motif,
                statut=r.statut,
                statut_libelle=LIBELLES_STATUT[r.statut],
            ),
        )
        for r in du_jour
    ]
    for plage in plages:
        debut = datetime.combine(jour, plage.heure_debut)
        while debut + duree <= datetime.combine(jour, plage.heure_fin):
            fin = debut + duree
            if not any(r.date_heure < fin and _fin(r) > debut for r in du_jour):
                periode = next((p for p in periodes if p.debut < fin and p.fin > debut), None)
                entrees.append(
                    EntreeAgenda(
                        type="bloque" if periode else "libre",
                        debut=debut,
                        fin=fin,
                        passe=debut < maintenant,
                        periode=PeriodeAgenda(
                            motif=periode.motif,
                            motif_libelle=LIBELLES_MOTIF_INDISPONIBILITE[periode.motif],
                            commentaire=periode.commentaire,
                        )
                        if periode
                        else None,
                    )
                )
            debut = fin
    return JourAgenda(
        date=jour,
        consultation=bool(plages),
        plages=[PlageJour(debut=h.heure_debut, fin=h.heure_fin) for h in plages],
        entrees=sorted(entrees, key=lambda e: e.debut),
    )


class AgendaService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.repository = AgendaRepository(session)
        self.horloge = horloge

    def agenda(self, medecin: Medecin, debut: date | None, fin: date | None) -> Agenda:
        maintenant = self.horloge()
        debut = debut or lundi_de(maintenant.date())
        fin = fin or debut + timedelta(days=6)
        if fin < debut:
            raise PeriodeInvalide("La date de fin doit suivre la date de début.")
        if (fin - debut).days >= DUREE_MAXIMALE:
            raise PeriodeInvalide(f"L'agenda se lit sur {DUREE_MAXIMALE} jours au plus.")
        clore_les_rendez_vous_passes(self.session, maintenant)  # RG11 : statuts à jour
        debut_dt, fin_dt = datetime.combine(debut, time.min), datetime.combine(fin + timedelta(days=1), time.min)
        rendez_vous = self.repository.rendez_vous_actifs([medecin.id], debut_dt, fin_dt)
        periodes = self.repository.indisponibilites([medecin.id], debut_dt, fin_dt)
        jours = [debut + timedelta(days=n) for n in range((fin - debut).days + 1)]
        return Agenda(
            medecin_id=medecin.id,
            medecin=f"Dr {medecin.utilisateur.prenom} {medecin.utilisateur.nom}",
            duree_creneau_minutes=medecin.duree_creneau_minutes,
            debut=debut,
            fin=fin,
            aujourdhui=maintenant.date(),
            jours=[journee(medecin, jour, rendez_vous, periodes, maintenant) for jour in jours],
        )
