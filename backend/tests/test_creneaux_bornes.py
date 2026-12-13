"""Bornes du calcul des créneaux (US09) : 4 heures avant, 2 mois après, jour sans horaire."""

from datetime import date, datetime, time

from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.services.creneaux_service import CreneauxService, ajouter_mois
from tests.utilitaires import creer_medecin


def service(session, maintenant):
    return CreneauxService(DisponibilitesRepository(session), horloge=lambda: maintenant)


def heures(creneaux):
    return [c.debut.strftime("%H:%M") for c in creneaux]


def test_un_creneau_a_exactement_4_heures_est_propose(session):
    medecin = creer_medecin(session, horaires=[(1, time(9), time(10))])

    creneaux = service(session, datetime(2026, 12, 8, 5, 0)).creneaux_du_jour(medecin, date(2026, 12, 8))

    assert heures(creneaux) == ["09:00", "09:30"]


def test_un_creneau_a_3_h_59_est_refuse(session):
    medecin = creer_medecin(session, horaires=[(1, time(9), time(10))])

    creneaux = service(session, datetime(2026, 12, 8, 5, 1)).creneaux_du_jour(medecin, date(2026, 12, 8))

    assert heures(creneaux) == ["09:30"]


def test_un_jour_passe_n_a_aucun_creneau(session):
    medecin = creer_medecin(session, horaires=[(0, time(9), time(12))])

    assert service(session, datetime(2026, 12, 8, 8, 0)).creneaux_du_jour(medecin, date(2026, 12, 7)) == []


def test_horizon_de_2_mois(session):
    # lundi 7 décembre 2026 à 08:00 → dernier début possible : dimanche 7 février 2027 à 08:00
    medecin = creer_medecin(session, horaires=[(6, time(7), time(9)), (0, time(7), time(9))])
    calcul = service(session, datetime(2026, 12, 7, 8, 0))

    assert heures(calcul.creneaux_du_jour(medecin, date(2027, 2, 7))) == ["07:00", "07:30", "08:00"]
    assert calcul.creneaux_du_jour(medecin, date(2027, 2, 8)) == []


def test_pas_de_prochain_jour_au_dela_de_l_horizon(session):
    medecin = creer_medecin(session, horaires=[(6, time(7), time(9))])

    assert service(session, datetime(2026, 12, 7, 8, 0)).prochain_jour_disponible(medecin, date(2027, 2, 7)) is None


def test_jour_sans_horaire_mais_medecin_ouvert_ailleurs(session):
    medecin = creer_medecin(session, horaires=[(2, time(9), time(10))])  # mercredi seulement
    calcul = service(session, datetime(2026, 12, 7, 8, 0))

    assert calcul.creneaux_du_jour(medecin, date(2026, 12, 8)) == []  # mardi
    assert calcul.prochain_jour_disponible(medecin, date(2026, 12, 8)) == date(2026, 12, 9)


def test_ajouter_mois_ramene_au_dernier_jour_du_mois():
    assert ajouter_mois(datetime(2026, 12, 31, 10, 0), 2) == datetime(2027, 2, 28, 10, 0)
    assert ajouter_mois(datetime(2027, 12, 31, 10, 0), 2) == datetime(2028, 2, 29, 10, 0)
    assert ajouter_mois(datetime(2026, 11, 15, 9, 0), 2) == datetime(2027, 1, 15, 9, 0)
