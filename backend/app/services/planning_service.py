"""Planning du secrétariat (US21, BF15) : une journée, tous les médecins actifs, filtrable par spécialité ou
par médecin.

Chaque colonne est la journée d'un médecin, calculée comme son agenda (US18) : rendez-vous (patient, motif, statut),
créneaux libres et périodes bloquées. Le secrétariat voit les motifs (BNF05).
"""

from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.repositories.agenda_repository import AgendaRepository
from app.schemas.planning import ColonnePlanning, CompteursPlanning, Planning
from app.services.agenda_service import journee
from app.services.cloture_service import clore_les_rendez_vous_passes
from app.services.creneaux_service import maintenant_clinique


class PlanningService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.repository = AgendaRepository(session)
        self.horloge = horloge

    def planning(
        self, jour: date | None = None, specialite: str | None = None, medecin_id: int | None = None
    ) -> Planning:
        maintenant = self.horloge()
        jour = jour or maintenant.date()
        clore_les_rendez_vous_passes(self.session, maintenant)  # RG11 : statuts à jour
        medecins = self.repository.medecins_actifs(specialite, medecin_id)
        ids = [m.id for m in medecins]
        debut, fin = datetime.combine(jour, time.min), datetime.combine(jour + timedelta(days=1), time.min)
        rendez_vous = self.repository.rendez_vous_actifs(ids, debut, fin) if ids else []
        periodes = self.repository.indisponibilites(ids, debut, fin) if ids else []

        colonnes = []
        for medecin in medecins:
            les_siens = [r for r in rendez_vous if r.medecin_id == medecin.id]
            ses_periodes = [p for p in periodes if p.medecin_id == medecin.id]
            jour_du_medecin = journee(medecin, jour, les_siens, ses_periodes, maintenant)
            colonnes.append(
                ColonnePlanning(
                    medecin_id=medecin.id,
                    medecin=f"Dr {medecin.utilisateur.prenom} {medecin.utilisateur.nom}",
                    specialites=sorted(s.nom for s in medecin.specialites),
                    duree_creneau_minutes=medecin.duree_creneau_minutes,
                    consultation=jour_du_medecin.consultation,
                    plages=jour_du_medecin.plages,
                    entrees=jour_du_medecin.entrees,
                )
            )
        entrees = [e for c in colonnes for e in c.entrees]
        return Planning(
            date=jour,
            aujourdhui=maintenant.date(),
            compteurs=CompteursPlanning(
                rendez_vous=sum(e.type == "rendez_vous" for e in entrees),
                creneaux_libres=sum(e.type == "libre" and not e.passe for e in entrees),
                annulations=self.repository.nombre_annulations(ids, debut, fin) if ids else 0,
            ),
            medecins=colonnes,
        )
