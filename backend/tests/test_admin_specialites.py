"""/admin/specialites (US25, BF23)."""

import pytest

from app.models import CodeRole, Specialite
from app.services.admin_specialites_service import creer_slug
from tests.utilitaires import creer_medecin, creer_specialite, creer_utilisateur, entetes


@pytest.fixture
def admin(session):
    return entetes(creer_utilisateur(session, CodeRole.ADMIN))


@pytest.fixture
def cardiologie(session):
    specialite = creer_specialite(session, "Cardiologie", "cardiologie")
    creer_medecin(session, specialites=[specialite])
    return specialite


def test_liste_avec_le_nombre_de_medecins(client, session, admin, cardiologie):
    creer_specialite(session, "Allergologie", "allergologie", active=False)

    reponse = client.get("/admin/specialites", headers=admin)

    assert reponse.status_code == 200
    assert [(s["nom"], s["nb_medecins"], s["active"]) for s in reponse.json()] == [
        ("Allergologie", 0, False),
        ("Cardiologie", 1, True),
    ]


def test_ajouter_une_specialite(client, session, admin):
    reponse = client.post("/admin/specialites", json={"nom": "  Médecine du sport "}, headers=admin)

    assert reponse.status_code == 201
    assert reponse.json() | {"id": 0} == {"id": 0, "nom": "Médecine du sport", "slug": "medecine-du-sport", "active": True, "nb_medecins": 0}


def test_un_nom_deja_pris_est_refuse(client, admin, cardiologie):
    reponse = client.post("/admin/specialites", json={"nom": "cardiologie"}, headers=admin)

    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Cette spécialité existe déjà."


def test_renommer_garde_le_slug(client, admin, cardiologie):
    reponse = client.patch(f"/admin/specialites/{cardiologie.id}", json={"nom": "Cardiologie adulte"}, headers=admin)

    assert reponse.status_code == 200
    assert reponse.json()["nom"] == "Cardiologie adulte"
    assert reponse.json()["slug"] == "cardiologie"


def test_desactiver_puis_reactiver(client, admin, cardiologie):
    assert client.patch(f"/admin/specialites/{cardiologie.id}", json={"active": False}, headers=admin).json()["active"] is False
    assert client.patch(f"/admin/specialites/{cardiologie.id}", json={"active": True}, headers=admin).json()["active"] is True


def test_une_specialite_rattachee_ne_peut_pas_etre_supprimee(client, session, admin, cardiologie):
    reponse = client.delete(f"/admin/specialites/{cardiologie.id}", headers=admin)

    assert reponse.status_code == 409
    assert "désactivez-la" in reponse.json()["detail"]
    assert session.get(Specialite, cardiologie.id) is not None


def test_une_specialite_sans_medecin_peut_etre_supprimee(client, session, admin):
    vide_id = creer_specialite(session, "Vide", "vide").id
    session.expunge_all()

    assert client.delete(f"/admin/specialites/{vide_id}", headers=admin).status_code == 204
    assert session.get(Specialite, vide_id) is None


def test_specialite_inconnue_404(client, admin):
    assert client.patch("/admin/specialites/999", json={"active": False}, headers=admin).status_code == 404


def test_reserve_a_l_administrateur(client, session):
    secretaire = creer_utilisateur(session, CodeRole.SECRETAIRE)

    assert client.get("/admin/specialites", headers=entetes(secretaire)).status_code == 403


@pytest.mark.parametrize(
    ("nom", "slug"),
    [("Médecine générale", "medecine-generale"), ("O.R.L.", "o-r-l"), ("Gynéco & obstétrique", "gyneco-obstetrique")],
)
def test_creer_slug(nom, slug):
    assert creer_slug(nom) == slug
