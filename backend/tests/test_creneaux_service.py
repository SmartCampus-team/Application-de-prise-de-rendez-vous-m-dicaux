"""Calcul des créneaux libres d'un médecin (US09) : RG04, RG05, RG07.

Horloge fixée au lundi 7 décembre 2026 à 08:00 (heure de la clinique).
"""

from datetime import date, datetime, time

import pytest

from app.models import Indisponibilite, MotifIndisponibilite, RendezVous, StatutRendezVous
from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.services.creneaux_service import CreneauxService
from tests.utilitaires import creer_medecin, creer_utilisateur

LUNDI = date(2026, 12, 7)
MARDI = date(2026, 12, 8)
MERCREDI = date(2026, 12, 9)
MAINTENANT = datetime(2026, 12, 7, 8, 0)


def heures(creneaux):
    return [c.debut.strftime("%H:%M") for c in creneaux]


@pytest.fixture
def service(session):
    return CreneauxService(DisponibilitesRepository(session), horloge=lambda: MAINTENANT)


@pytest.fixture
def medecin(session):
    # mardi 09:00–12:00 et 14:00–16:00, mercredi 09:00–10:00, créneaux de 30 min
    return creer_medecin(
        session,
        horaires=[(1, time(9), time(12)), (1, time(14), time(16)), (2, time(9), time(10))],
        duree=30,
    )


def reserver(session, medecin, debut, statut=StatutRendezVous.A_VENIR, duree=30):
    """Crée un rendez-vous « à venir », puis lui donne le statut voulu (comme dans la vraie vie)."""
    patient = creer_utilisateur(session)
    rendez_vous = RendezVous(
        patient=patient.patient,
        medecin=medecin,
        date_heure=debut,
        duree_minutes=duree,
        motif="Consultation",
        cree_par=patient,
    )
    session.add(rendez_vous)
    session.commit()
    if statut != StatutRendezVous.A_VENIR:
        rendez_vous.statut = statut
        session.commit()


def test_creneaux_calcules_a_partir_des_horaires_et_de_la_duree(service, medecin):
    assert heures(service.creneaux_du_jour(medecin, MARDI)) == [
        "09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "14:00", "14:30", "15:00", "15:30",
    ]  # fmt: skip


def test_la_duree_du_creneau_est_propre_au_medecin_rg04(service, session):
    medecin = creer_medecin(session, horaires=[(1, time(9), time(12))], duree=45)

    creneaux = service.creneaux_du_jour(medecin, MARDI)

    assert heures(creneaux) == ["09:00", "09:45", "10:30", "11:15"]
    assert creneaux[-1].fin == datetime(2026, 12, 8, 12, 0)


def test_un_jour_sans_horaire_n_a_aucun_creneau(service, medecin):
    assert service.creneaux_du_jour(medecin, LUNDI) == []


def test_un_creneau_reserve_n_est_plus_propose_rg05(service, session, medecin):
    reserver(session, medecin, datetime(2026, 12, 8, 10, 0))

    assert "10:00" not in heures(service.creneaux_du_jour(medecin, MARDI))


def test_un_rendez_vous_annule_libere_le_creneau(service, session, medecin):
    reserver(session, medecin, datetime(2026, 12, 8, 10, 0), statut=StatutRendezVous.ANNULE)

    assert "10:00" in heures(service.creneaux_du_jour(medecin, MARDI))


def test_un_rendez_vous_plus_long_bloque_tous_les_creneaux_qu_il_chevauche(service, session, medecin):
    reserver(session, medecin, datetime(2026, 12, 8, 10, 0), duree=60)

    assert heures(service.creneaux_du_jour(medecin, MARDI))[:4] == ["09:00", "09:30", "11:00", "11:30"]


def test_une_periode_bloquee_est_exclue(service, session, medecin):
    session.add(
        Indisponibilite(
            medecin=medecin,
            debut=datetime(2026, 12, 8, 14, 0),
            fin=datetime(2026, 12, 8, 18, 0),
            motif=MotifIndisponibilite.REUNION,
        )
    )
    session.commit()

    assert heures(service.creneaux_du_jour(medecin, MARDI)) == ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30"]


def test_pas_de_creneau_a_moins_de_4_heures_rg07(session, medecin):
    service = CreneauxService(DisponibilitesRepository(session), horloge=lambda: datetime(2026, 12, 8, 6, 30))

    assert heures(service.creneaux_du_jour(medecin, MARDI))[:2] == ["10:30", "11:00"]


def test_prochain_jour_disponible(service, session, medecin):
    for heure in (9, 9.5):
        reserver(session, medecin, datetime(2026, 12, 9, int(heure), 30 if heure % 1 else 0))

    # lundi : pas d'horaire ; mardi : libre
    assert service.prochain_jour_disponible(medecin, apres=LUNDI) == MARDI
    # après mardi : mercredi est complet, le suivant est le mardi 15
    assert service.prochain_jour_disponible(medecin, apres=MARDI) == date(2026, 12, 15)


def test_aucun_prochain_jour_sans_horaires(service, session):
    medecin = creer_medecin(session, horaires=[])

    assert service.prochain_jour_disponible(medecin, apres=LUNDI) is None
