"""US13 · Consulter mes rendez-vous à venir (BF11) et règle des 3 heures (RG08)."""

from datetime import datetime, time, timedelta

import pytest

from app.models import StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
SEMAINE = [(jour, time(8), time(18)) for jour in range(7)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    pediatrie = creer_specialite(session, "Pédiatrie")
    return {
        "benali": creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE),
        "tazi": creer_medecin(session, "Nadia", "Tazi", specialites=[pediatrie], horaires=SEMAINE, duree=45),
        "patient": creer_utilisateur(session, prenom="Sara", nom="Bennani"),
    }


def a_venir(client, patient, **parametres):
    reponse = client.get("/moi/rendez-vous", params={"periode": "a_venir", **parametres}, headers=entetes(patient))
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_a_venir_du_plus_proche_au_plus_lointain(client, session, cabinet):
    sara = cabinet["patient"]
    creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 15, 10, 0), motif="Vaccin")
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 8, 9, 0), motif="Contrôle")

    rendez_vous = a_venir(client, sara)

    assert [(r["medecin"], r["debut"]) for r in rendez_vous] == [
        ("Dr Salma Benali", "2026-12-08T09:00:00"),
        ("Dr Nadia Tazi", "2026-12-15T10:00:00"),
    ]
    carte = rendez_vous[1]
    assert carte["specialites"] == ["Pédiatrie"]
    assert carte["fin"] == "2026-12-15T10:45:00"
    assert carte["motif"] == "Vaccin"
    assert carte["statut_libelle"] == "À venir"


def test_ni_annules_ni_passes_ni_ceux_des_autres(client, session, cabinet):
    sara, karim = cabinet["patient"], creer_utilisateur(session)
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 9, 9, 0), StatutRendezVous.ANNULE)
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 4, 9, 0))  # passé, pas encore clos
    creer_rendez_vous(session, karim, cabinet["benali"], datetime(2026, 12, 10, 9, 0))
    en_cours = creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 7, 7, 30))  # finit à 08:15

    assert [r["id"] for r in a_venir(client, sara)] == [en_cours.id]


@pytest.mark.parametrize(
    ("ecart", "modifiable"),
    [(timedelta(hours=3, minutes=1), True), (timedelta(hours=3), False), (timedelta(hours=2, minutes=59), False)],
)
def test_rg08_modifiable_seulement_a_plus_de_3_heures(client, session, cabinet, ecart, modifiable):
    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], MAINTENANT + ecart)
    (rendez_vous,) = a_venir(client, cabinet["patient"])
    assert rendez_vous["modifiable"] is modifiable


def test_l_accueil_lit_le_prochain_rendez_vous(client, session, cabinet):
    sara = cabinet["patient"]
    creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 15, 10, 0))
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 8, 9, 0))
    (prochain,) = a_venir(client, sara, limite=1)
    assert prochain["debut"] == "2026-12-08T09:00:00"


def test_aucun_rendez_vous(client, cabinet):
    assert a_venir(client, cabinet["patient"]) == []


def test_periode_inconnue_refusee(client, cabinet):
    reponse = client.get("/moi/rendez-vous", params={"periode": "demain"}, headers=entetes(cabinet["patient"]))
    assert reponse.status_code == 422
