"""GET /medecins/{id} et GET /medecins/{id}/creneaux (US09)."""

from datetime import datetime, time

import pytest

from app.main import app
from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.routers.disponibilites import get_creneaux_service
from app.services.creneaux_service import CreneauxService
from tests.utilitaires import creer_medecin, creer_specialite

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi


@pytest.fixture
def horloge_fixee(moteur):
    from sqlalchemy.orm import Session

    def service_de_test():
        with Session(moteur) as session_api:
            yield CreneauxService(DisponibilitesRepository(session_api), horloge=lambda: MAINTENANT)

    app.dependency_overrides[get_creneaux_service] = service_de_test
    yield
    app.dependency_overrides.pop(get_creneaux_service, None)


@pytest.fixture
def benali(session):
    cardiologie = creer_specialite(session, "Cardiologie")
    return creer_medecin(
        session, "Salma", "Benali", specialites=[cardiologie], horaires=[(1, time(9), time(10)), (3, time(14), time(15))]
    )


def test_fiche_du_medecin(client, benali):
    reponse = client.get(f"/medecins/{benali.id}")

    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["nom_affiche"] == "Dr Salma Benali"
    assert corps["jours_consultation"] == [1, 3]
    assert corps["duree_creneau_minutes"] == 30


def test_medecin_inconnu_ou_desactive_404(client, session):
    inactif = creer_medecin(session, "Omar", "Berrada", actif=False)

    assert client.get("/medecins/999").status_code == 404
    assert client.get(f"/medecins/{inactif.id}").status_code == 404
    assert client.get(f"/medecins/{inactif.id}/creneaux").status_code == 404


def test_creneaux_d_un_jour(client, benali, horloge_fixee):
    reponse = client.get(f"/medecins/{benali.id}/creneaux?date=2026-12-08")

    assert reponse.status_code == 200
    assert reponse.json() == {
        "medecin_id": benali.id,
        "date": "2026-12-08",
        "duree_minutes": 30,
        "creneaux": [
            {"debut": "2026-12-08T09:00:00", "fin": "2026-12-08T09:30:00"},
            {"debut": "2026-12-08T09:30:00", "fin": "2026-12-08T10:00:00"},
        ],
        "prochain_jour_disponible": None,
        "aujourdhui": "2026-12-07",
        "dernier_jour_reservable": "2027-02-07",
    }


def test_jour_sans_creneau_donne_le_prochain_jour_disponible(client, benali, horloge_fixee):
    corps = client.get(f"/medecins/{benali.id}/creneaux?date=2026-12-07").json()

    assert corps["creneaux"] == []
    assert corps["prochain_jour_disponible"] == "2026-12-08"


def test_sans_date_le_jour_par_defaut_est_aujourd_hui(client, benali, horloge_fixee):
    assert client.get(f"/medecins/{benali.id}/creneaux").json()["date"] == "2026-12-07"


def test_date_mal_formee_422(client, benali):
    assert client.get(f"/medecins/{benali.id}/creneaux?date=08-12-2026").status_code == 422
