"""Horaires de consultation et durée de créneau (US08, BF15, RG03, RG04)."""

from datetime import datetime, time

import pytest

from app.models import CodeRole, RendezVous
from tests.utilitaires import creer_medecin, creer_utilisateur, entetes

SEMAINE = {
    "duree_creneau_minutes": 20,
    "plages": [
        {"jour_semaine": 0, "heure_debut": "09:00", "heure_fin": "12:00"},
        {"jour_semaine": 0, "heure_debut": "14:00", "heure_fin": "17:00"},
        {"jour_semaine": 2, "heure_debut": "08:30", "heure_fin": "11:00"},
    ],
}


@pytest.fixture
def benali(session):
    return creer_medecin(session, "Salma", "Benali", horaires=[(1, time(9), time(12))])


@pytest.fixture
def secretaire(session):
    return creer_utilisateur(session, CodeRole.SECRETAIRE)


def test_le_medecin_lit_ses_horaires(client, benali):
    reponse = client.get(f"/medecins/{benali.id}/horaires", headers=entetes(benali.utilisateur))

    assert reponse.status_code == 200
    assert reponse.json() == {
        "medecin_id": benali.id,
        "nom_affiche": "Dr Salma Benali",
        "duree_creneau_minutes": 30,
        "plages": [{"jour_semaine": 1, "heure_debut": "09:00:00", "heure_fin": "12:00:00"}],
    }


def test_le_medecin_remplace_ses_horaires_et_sa_duree(client, benali):
    reponse = client.put(f"/medecins/{benali.id}/horaires", json=SEMAINE, headers=entetes(benali.utilisateur))

    assert reponse.status_code == 200
    assert reponse.json()["duree_creneau_minutes"] == 20
    assert [(p["jour_semaine"], p["heure_debut"]) for p in reponse.json()["plages"]] == [
        (0, "09:00:00"),
        (0, "14:00:00"),
        (2, "08:30:00"),
    ]


def test_un_medecin_ne_modifie_pas_les_horaires_d_un_autre(client, session, benali):
    collegue = creer_medecin(session, "Karim", "Alaoui")

    reponse = client.put(f"/medecins/{benali.id}/horaires", json=SEMAINE, headers=entetes(collegue.utilisateur))

    assert reponse.status_code == 403


def test_la_secretaire_modifie_les_horaires_de_tous_les_medecins(client, benali, secretaire):
    reponse = client.put(f"/medecins/{benali.id}/horaires", json=SEMAINE, headers=entetes(secretaire))

    assert reponse.status_code == 200


@pytest.mark.parametrize("code_role", [CodeRole.PATIENT, CodeRole.ADMIN])
def test_patient_et_admin_n_ont_pas_acces(client, session, benali, code_role):
    compte = creer_utilisateur(session, code_role)

    assert client.get(f"/medecins/{benali.id}/horaires", headers=entetes(compte)).status_code == 403


@pytest.mark.parametrize(
    "plages",
    [
        [{"jour_semaine": 0, "heure_debut": "12:00", "heure_fin": "09:00"}],  # début après la fin
        [{"jour_semaine": 0, "heure_debut": "09:00", "heure_fin": "09:00"}],  # plage vide
        [
            {"jour_semaine": 0, "heure_debut": "09:00", "heure_fin": "12:00"},
            {"jour_semaine": 0, "heure_debut": "11:00", "heure_fin": "13:00"},
        ],  # chevauchement
        [{"jour_semaine": 7, "heure_debut": "09:00", "heure_fin": "12:00"}],  # jour inexistant
    ],
)
def test_plages_invalides_refusees(client, benali, plages):
    reponse = client.put(
        f"/medecins/{benali.id}/horaires",
        json={"duree_creneau_minutes": 30, "plages": plages},
        headers=entetes(benali.utilisateur),
    )

    assert reponse.status_code == 422


def test_plages_qui_se_touchent_acceptees(client, benali):
    plages = [
        {"jour_semaine": 0, "heure_debut": "09:00", "heure_fin": "12:00"},
        {"jour_semaine": 0, "heure_debut": "12:00", "heure_fin": "13:00"},
    ]

    reponse = client.put(
        f"/medecins/{benali.id}/horaires",
        json={"duree_creneau_minutes": 30, "plages": plages},
        headers=entetes(benali.utilisateur),
    )

    assert reponse.status_code == 200


@pytest.mark.parametrize("duree", [0, 7, 125])
def test_duree_de_creneau_invalide(client, benali, duree):
    reponse = client.put(
        f"/medecins/{benali.id}/horaires",
        json={**SEMAINE, "duree_creneau_minutes": duree},
        headers=entetes(benali.utilisateur),
    )

    assert reponse.status_code == 422


def test_changer_les_horaires_ne_supprime_aucun_rendez_vous(client, session, benali):
    patient = creer_utilisateur(session)
    session.add(
        RendezVous(
            patient=patient.patient,
            medecin=benali,
            date_heure=datetime(2026, 12, 8, 10, 0),
            duree_minutes=30,
            motif="Contrôle",
            cree_par=patient,
        )
    )
    session.commit()

    client.put(f"/medecins/{benali.id}/horaires", json={"duree_creneau_minutes": 30, "plages": []}, headers=entetes(benali.utilisateur))

    assert session.query(RendezVous).count() == 1


def test_liste_des_medecins_geres(client, session, benali, secretaire):
    creer_medecin(session, "Karim", "Alaoui")

    pour_le_medecin = client.get("/horaires/medecins", headers=entetes(benali.utilisateur)).json()
    pour_la_secretaire = client.get("/horaires/medecins", headers=entetes(secretaire)).json()

    assert [m["nom_affiche"] for m in pour_le_medecin] == ["Dr Salma Benali"]
    assert [m["nom_affiche"] for m in pour_la_secretaire] == ["Dr Karim Alaoui", "Dr Salma Benali"]
