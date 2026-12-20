"""US24 · Rechercher un patient (nom, téléphone, e-mail) et consulter sa fiche (BF16)."""

from datetime import datetime

import pytest

from app.models import CodeRole, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 16, 10, 0)


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    sara = creer_utilisateur(session, prenom="Sara", nom="Bennani", email="sara.bennani@exemple.test")
    sara.telephone = "06 00 00 00 01"
    elise = creer_utilisateur(session, prenom="Élise", nom="Benali", email="elise@exemple.test")
    hamza = creer_utilisateur(session, prenom="Hamza", nom="Idrissi", email="hamza@exemple.test")
    hamza.telephone = "+212 6 11 22 33 44"
    session.commit()
    return {
        "sara": sara,
        "elise": elise,
        "hamza": hamza,
        "benali": creer_medecin(session, "Salma", "Benali"),
        "secretaire": entetes(creer_utilisateur(session, CodeRole.SECRETAIRE)),
    }


def chercher(client, cabinet, q):
    reponse = client.get("/secretariat/patients", params={"q": q}, headers=cabinet["secretaire"])
    assert reponse.status_code == 200, reponse.text
    return [f"{p['prenom']} {p['nom']}" for p in reponse.json()]


@pytest.mark.parametrize(
    ("recherche", "attendu"),
    [
        ("ben", ["Élise Benali", "Sara Bennani"]),  # par nom, triés par nom ; le médecin Benali n'est pas un patient
        ("ELISE", ["Élise Benali"]),  # sans accents ni majuscules
        ("bennani sara", ["Sara Bennani"]),  # dans n'importe quel ordre
        ("0600000001", ["Sara Bennani"]),  # téléphone sans espaces
        ("06 00", ["Sara Bennani"]),
        ("0611223344", ["Hamza Idrissi"]),  # enregistré en +212 6 11 22 33 44
        ("+212611", ["Hamza Idrissi"]),
        ("hamza@exemple", ["Hamza Idrissi"]),  # par adresse e-mail
        ("zz", []),
    ],
)
def test_rechercher_par_nom_telephone_ou_email(client, cabinet, recherche, attendu):
    assert chercher(client, cabinet, recherche) == attendu


def test_une_lettre_ne_suffit_pas(client, cabinet):
    assert client.get("/secretariat/patients", params={"q": "b"}, headers=cabinet["secretaire"]).status_code == 422


def test_prochain_rendez_vous_dans_les_resultats(client, session, cabinet):
    sara, benali = cabinet["sara"], cabinet["benali"]
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 18, 9, 0))
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 10, 9, 0), StatutRendezVous.TERMINE)
    reponse = client.get("/secretariat/patients", params={"q": "sara"}, headers=cabinet["secretaire"]).json()
    assert reponse[0]["prochain_rendez_vous"] == "2026-12-18T09:00:00"


def test_fiche_patient_a_venir_et_historique(client, session, cabinet):
    sara, benali = cabinet["sara"], cabinet["benali"]
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 18, 9, 0), motif="Palpitations")
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 15, 9, 0))  # passé, encore « À venir » : RG11
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 1, 9, 0), StatutRendezVous.ANNULE)

    reponse = client.get(f"/secretariat/patients/{sara.patient.id}", headers=cabinet["secretaire"])

    fiche = reponse.json()
    assert (fiche["prenom"], fiche["telephone"]) == ("Sara", "06 00 00 00 01")
    assert fiche["email"] == "sara.bennani@exemple.test"
    assert [(r["debut"], r["motif"]) for r in fiche["a_venir"]] == [("2026-12-18T09:00:00", "Palpitations")]
    assert [(r["debut"][:10], r["statut_libelle"]) for r in fiche["historique"]] == [
        ("2026-12-15", "Terminé"),
        ("2026-12-01", "Annulé"),
    ]
    assert fiche["a_venir"][0]["medecin"] == "Dr Salma Benali"


def test_fiche_introuvable(client, cabinet):
    assert client.get("/secretariat/patients/999", headers=cabinet["secretaire"]).status_code == 404


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN, CodeRole.ADMIN])
def test_reserve_au_secretariat(client, session, cabinet, role):
    entetes_role = entetes(creer_utilisateur(session, role))
    assert client.get("/secretariat/patients", params={"q": "sara"}, headers=entetes_role).status_code == 403
    assert client.get(f"/secretariat/patients/{cabinet['sara'].patient.id}", headers=entetes_role).status_code == 403
