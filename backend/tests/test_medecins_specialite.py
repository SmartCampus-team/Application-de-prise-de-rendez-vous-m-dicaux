"""Filtre ?specialite= de GET /medecins (US06, BF05)."""

import pytest

from tests.utilitaires import creer_medecin, creer_specialite


@pytest.fixture
def clinique(session):
    cardiologie = creer_specialite(session, "Cardiologie", "cardiologie")
    pediatrie = creer_specialite(session, "Pédiatrie", "pediatrie")
    generaliste = creer_specialite(session, "Médecine générale", "generaliste")
    fermee = creer_specialite(session, "Fermée", "fermee", active=False)
    creer_medecin(session, "Salma", "Benali", specialites=[cardiologie])
    creer_medecin(session, "Hind", "Lahlou", specialites=[cardiologie, generaliste])
    creer_medecin(session, "Nadia", "Tazi", specialites=[pediatrie, fermee])
    creer_medecin(session, "Omar", "Berrada", specialites=[cardiologie], actif=False)


def noms(client, url):
    return [m["nom"] for m in client.get(url).json()]


def test_filtre_par_specialite(client, clinique):
    assert noms(client, "/medecins?specialite=cardiologie") == ["Benali", "Lahlou"]
    assert noms(client, "/medecins?specialite=pediatrie") == ["Tazi"]


def test_un_medecin_a_plusieurs_specialites_apparait_dans_chacune(client, clinique):
    assert "Lahlou" in noms(client, "/medecins?specialite=generaliste")
    assert "Lahlou" in noms(client, "/medecins?specialite=cardiologie")


def test_specialite_inconnue_ou_desactivee_ne_renvoie_aucun_medecin(client, clinique):
    assert client.get("/medecins?specialite=inconnue").json() == []
    assert client.get("/medecins?specialite=fermee").json() == []


def test_sans_filtre_tous_les_medecins_actifs(client, clinique):
    assert noms(client, "/medecins") == ["Benali", "Lahlou", "Tazi"]
