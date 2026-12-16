"""US14 · Consulter l'historique de mes rendez-vous (BF11), écrits avant le code (TDD : RG11, RG12).

RG11 : un rendez-vous passé non annulé devient « Terminé » automatiquement, ou reste « Absent » si le
médecin l'a indiqué. RG12 : aucun rendez-vous n'est jamais supprimé.
"""

from datetime import datetime, time

import pytest
from sqlalchemy import func, select

from app.models import RendezVous, StatutRendezVous
from app.services.cloture_service import clore_les_rendez_vous_passes
from tests.test_matrice_roles import routes_api
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 10, 0)  # lundi 10:00
JOURNEE = [(jour, time(8), time(18)) for jour in range(7)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    return {
        "benali": creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=JOURNEE),
        "tazi": creer_medecin(session, "Nadia", "Tazi", horaires=JOURNEE),
        "patient": creer_utilisateur(session, prenom="Sara", nom="Bennani"),
    }


def historique(client, patient):
    reponse = client.get("/moi/rendez-vous", params={"periode": "historique"}, headers=entetes(patient))
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_rg11_un_rendez_vous_passe_devient_termine(client, session, cabinet):
    hier = creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 6, 9, 0))

    (rendez_vous,) = historique(client, cabinet["patient"])

    assert rendez_vous["id"] == hier.id
    assert rendez_vous["statut"] == "termine"
    assert rendez_vous["statut_libelle"] == "Terminé"
    session.expire_all()
    assert session.get(RendezVous, hier.id).statut == StatutRendezVous.TERMINE  # enregistré en base


def test_rg11_un_rendez_vous_en_cours_reste_a_venir(client, session, cabinet):
    en_cours = creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 7, 9, 45))
    assert historique(client, cabinet["patient"]) == []
    a_venir = client.get("/moi/rendez-vous", params={"periode": "a_venir"}, headers=entetes(cabinet["patient"]))
    assert [r["id"] for r in a_venir.json()] == [en_cours.id]


def test_rg11_un_patient_absent_reste_absent(client, session, cabinet):
    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 4, 9, 0), StatutRendezVous.ABSENT)
    (rendez_vous,) = historique(client, cabinet["patient"])
    assert rendez_vous["statut_libelle"] == "Absent"


def test_historique_du_plus_recent_au_plus_ancien(client, session, cabinet):
    sara = cabinet["patient"]
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 11, 2, 9, 0))
    creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 20, 9, 0), StatutRendezVous.ANNULE)
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 11, 23, 9, 0), StatutRendezVous.ABSENT)
    creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 9, 9, 0))  # à venir : pas dans l'historique

    statuts = [(r["debut"], r["statut"]) for r in historique(client, sara)]

    assert statuts == [
        ("2026-12-20T09:00:00", "annule"),
        ("2026-11-23T09:00:00", "absent"),
        ("2026-11-02T09:00:00", "termine"),
    ]


def test_historique_des_autres_patients_invisible(client, session, cabinet):
    autre = creer_utilisateur(session)
    creer_rendez_vous(session, autre, cabinet["benali"], datetime(2026, 12, 1, 9, 0))
    assert historique(client, cabinet["patient"]) == []


def test_la_cloture_ne_touche_que_les_rendez_vous_finis(session, cabinet):
    sara = cabinet["patient"]
    fini = creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 7, 9, 0))  # 09:00-09:30
    en_cours = creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 7, 9, 45))  # 09:45-10:15
    annule = creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 1, 9, 0), StatutRendezVous.ANNULE)

    assert clore_les_rendez_vous_passes(session, MAINTENANT) == 1
    assert (fini.statut, en_cours.statut, annule.statut) == (
        StatutRendezVous.TERMINE,
        StatutRendezVous.A_VENIR,
        StatutRendezVous.ANNULE,
    )
    assert clore_les_rendez_vous_passes(session, MAINTENANT) == 0  # rien à refaire


def test_rg12_aucune_route_ne_supprime_un_rendez_vous(client, session, cabinet):
    routes = [(chemin, route.methods) for chemin, route in routes_api() if "rendez-vous" in chemin]
    assert ("/rendez-vous", {"POST"}) in routes  # la liste des routes est bien lue
    assert [chemin for chemin, methodes in routes if "DELETE" in methodes] == []

    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 1, 9, 0))
    historique(client, cabinet["patient"])
    assert session.scalar(select(func.count()).select_from(RendezVous)) == 1  # clos, pas supprimé
