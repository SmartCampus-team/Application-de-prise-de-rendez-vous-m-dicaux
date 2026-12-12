"""Paramètre ?q= de GET /medecins (US07, BF05)."""

import pytest

from app.services.medecin_service import normaliser
from tests.utilitaires import creer_medecin, creer_specialite


@pytest.fixture
def clinique(session):
    cardiologie = creer_specialite(session, "Cardiologie", "cardiologie")
    pediatrie = creer_specialite(session, "Pédiatrie", "pediatrie")
    creer_medecin(session, "Salma", "Benali", specialites=[cardiologie])
    creer_medecin(session, "Élise", "Bénard", specialites=[pediatrie])
    creer_medecin(session, "Youssef", "El Amrani", specialites=[cardiologie])
    creer_medecin(session, "Nadia", "Tazi", specialites=[pediatrie])


def noms(client, url):
    return [m["nom"] for m in client.get(url).json()]


def test_recherche_partielle(client, clinique):
    assert noms(client, "/medecins?q=ben") == ["Benali", "Bénard"]
    assert noms(client, "/medecins?q=amra") == ["El Amrani"]


def test_insensible_aux_majuscules_et_aux_accents(client, clinique):
    assert noms(client, "/medecins?q=benali") == ["Benali"]
    assert noms(client, "/medecins?q=BENARD") == ["Bénard"]
    assert noms(client, "/medecins?q=elise") == ["Bénard"]


def test_prenom_puis_nom_ou_nom_puis_prenom(client, clinique):
    assert noms(client, "/medecins?q=salma benali") == ["Benali"]
    assert noms(client, "/medecins?q=benali salma") == ["Benali"]
    assert noms(client, "/medecins?q=Dr Tazi") == ["Tazi"]


def test_se_combine_avec_la_specialite(client, clinique):
    assert noms(client, "/medecins?q=ben&specialite=cardiologie") == ["Benali"]
    assert noms(client, "/medecins?q=ben&specialite=pediatrie") == ["Bénard"]


def test_au_moins_deux_caracteres(client, clinique):
    assert client.get("/medecins?q=b").status_code == 422
    assert client.get("/medecins?q=be").status_code == 200


def test_aucun_resultat(client, clinique):
    assert client.get("/medecins?q=zzz").json() == []


def test_normaliser():
    assert normaliser("  Élise   BÉNARD ") == "elise benard"
