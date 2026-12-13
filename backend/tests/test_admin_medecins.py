"""/admin/medecins (US26, BF22, RG02, RG03)."""

from datetime import datetime

import pytest

from app.models import CodeRole, RendezVous
from tests.utilitaires import creer_medecin, creer_specialite, creer_utilisateur, entetes


@pytest.fixture
def admin(session):
    return entetes(creer_utilisateur(session, CodeRole.ADMIN))


@pytest.fixture
def specialites(session):
    return creer_specialite(session, "Cardiologie", "cardiologie"), creer_specialite(session, "Pédiatrie", "pediatrie")


def nouveau(specialite_ids, **champs):
    return {
        "prenom": "Rachid",
        "nom": "Fassi",
        "email": "rachid.fassi@atlas-sante.test",
        "telephone": "0522000000",
        "specialite_ids": specialite_ids,
        "presentation": "Cardiologue.",
        "duree_creneau_minutes": 20,
        **champs,
    }


def test_ajouter_un_medecin_cree_son_compte_avec_un_mot_de_passe_provisoire(client, admin, specialites):
    cardiologie, _ = specialites

    reponse = client.post("/admin/medecins", json=nouveau([cardiologie.id]), headers=admin)

    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["specialites"] == [{"id": cardiologie.id, "nom": "Cardiologie"}]
    assert corps["duree_creneau_minutes"] == 20
    assert len(corps["mot_de_passe_provisoire"]) >= 12

    connexion = client.post(
        "/auth/login", json={"email": "rachid.fassi@atlas-sante.test", "mot_de_passe": corps["mot_de_passe_provisoire"]}
    )
    assert connexion.status_code == 200
    assert connexion.json()["utilisateur"]["role"] == "medecin"


def test_le_medecin_ajoute_apparait_dans_la_recherche(client, admin, specialites):
    cardiologie, _ = specialites
    client.post("/admin/medecins", json=nouveau([cardiologie.id]), headers=admin)

    assert "Fassi" in [m["nom"] for m in client.get("/admin/medecins", headers=admin).json()]


def test_au_moins_une_specialite_rg03(client, admin):
    assert client.post("/admin/medecins", json=nouveau([]), headers=admin).status_code == 422


def test_specialite_desactivee_ou_inconnue_refusee(client, session, admin):
    fermee = creer_specialite(session, "Fermée", "fermee", active=False)

    assert client.post("/admin/medecins", json=nouveau([fermee.id]), headers=admin).status_code == 422
    assert client.post("/admin/medecins", json=nouveau([999]), headers=admin).status_code == 422


def test_adresse_deja_utilisee(client, session, admin, specialites):
    creer_utilisateur(session, CodeRole.PATIENT, email="rachid.fassi@atlas-sante.test")

    assert client.post("/admin/medecins", json=nouveau([specialites[0].id]), headers=admin).status_code == 409


def test_modifier_les_specialites_et_la_presentation(client, session, admin, specialites):
    cardiologie, pediatrie = specialites
    medecin = creer_medecin(session, specialites=[cardiologie])

    reponse = client.patch(
        f"/admin/medecins/{medecin.id}",
        json={"specialite_ids": [pediatrie.id], "presentation": "Pédiatre."},
        headers=admin,
    )

    assert reponse.status_code == 200
    assert [s["nom"] for s in reponse.json()["specialites"]] == ["Pédiatrie"]
    assert reponse.json()["presentation"] == "Pédiatre."


def test_desactiver_garde_les_rendez_vous_et_bloque_la_connexion(client, session, admin, specialites):
    medecin = creer_medecin(session, specialites=[specialites[0]])
    patient = creer_utilisateur(session)
    session.add(
        RendezVous(
            patient=patient.patient,
            medecin=medecin,
            date_heure=datetime(2026, 12, 8, 10),
            duree_minutes=30,
            motif="Contrôle",
            cree_par=patient,
        )
    )
    session.commit()

    reponse = client.patch(f"/admin/medecins/{medecin.id}", json={"actif": False}, headers=admin)

    assert reponse.status_code == 200
    assert reponse.json()["actif"] is False
    assert session.query(RendezVous).count() == 1
    assert client.get(f"/auth/moi", headers=entetes(medecin.utilisateur)).status_code == 401


def test_medecin_inconnu_404(client, admin):
    assert client.patch("/admin/medecins/999", json={"actif": False}, headers=admin).status_code == 404


def test_reserve_a_l_administrateur(client, session):
    medecin = creer_utilisateur(session, CodeRole.MEDECIN)

    assert client.get("/admin/medecins", headers=entetes(medecin)).status_code == 403
