"""US10 · Réserver un créneau libre avec un motif (BF07), écrits avant le code (TDD).

Règles : RG05 (un créneau pris disparaît), RG06 (pas deux rendez-vous en même temps, pas deux rendez-vous
à venir chez le même médecin), RG07 (au moins 4 heures avant, au plus 2 mois après), BNF13 (auteur et date).
Heure de la clinique figée au lundi 7 décembre 2026, 08:00.
"""

from datetime import datetime, time

import pytest

from app.models import RendezVous, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
MARDI_9H = "2026-12-08T09:00:00"
SEMAINE = [(jour, debut, fin) for jour in range(5) for debut, fin in ((time(9), time(12)), (time(14), time(17)))]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    benali = creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE, duree=30)
    tazi = creer_medecin(session, "Nadia", "Tazi", specialites=[cardiologie], horaires=SEMAINE, duree=45)
    patient = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    return {"benali": benali, "tazi": tazi, "patient": patient}


def reserver(client, patient, medecin, debut=MARDI_9H, motif="Douleurs thoraciques à l'effort"):
    return client.post(
        "/rendez-vous",
        headers=entetes(patient),
        json={"medecin_id": medecin.id, "debut": debut, "motif": motif},
    )


def test_reserver_un_creneau_libre(client, session, cabinet):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"])
    assert reponse.status_code == 201, reponse.text
    corps = reponse.json()
    assert corps["medecin"] == "Dr Salma Benali"
    assert corps["specialites"] == ["Cardiologie"]
    assert corps["debut"] == MARDI_9H
    assert corps["fin"] == "2026-12-08T09:30:00"
    assert corps["motif"] == "Douleurs thoraciques à l'effort"
    assert corps["statut"] == "a_venir"
    assert corps["statut_libelle"] == "À venir"

    rendez_vous = session.get(RendezVous, corps["id"])
    assert rendez_vous.cree_par_id == cabinet["patient"].id  # BNF13 : auteur
    assert rendez_vous.cree_le is not None  # BNF13 : date de création
    assert rendez_vous.duree_minutes == 30


def test_le_creneau_reserve_disparait_des_disponibilites(client, cabinet):
    assert reserver(client, cabinet["patient"], cabinet["benali"]).status_code == 201
    creneaux = client.get(f"/medecins/{cabinet['benali'].id}/creneaux", params={"date": "2026-12-08"}).json()
    debuts = [c["debut"] for c in creneaux["creneaux"]]
    assert MARDI_9H not in debuts
    assert "2026-12-08T09:30:00" in debuts


@pytest.mark.parametrize(
    ("motif", "message"),
    [("", "Indiquez le motif"), ("    ", "Indiquez le motif"), ("x" * 201, "200 caractères")],
)
def test_motif_obligatoire_et_limite_a_200_caracteres(client, cabinet, motif, message):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], motif=motif)
    assert reponse.status_code == 422
    erreur = reponse.json()["detail"][0]
    assert erreur["loc"][-1] == "motif"
    assert message in erreur["msg"]


def test_motif_de_200_caracteres_accepte(client, cabinet):
    assert reserver(client, cabinet["patient"], cabinet["benali"], motif="x" * 200).status_code == 201


def test_rg07_refuse_a_moins_de_4_heures(client, cabinet):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut="2026-12-07T11:30:00")
    assert reponse.status_code == 422
    assert "4 heures" in reponse.json()["detail"]


def test_rg07_accepte_a_plus_de_4_heures(client, cabinet):
    assert reserver(client, cabinet["patient"], cabinet["benali"], debut="2026-12-07T14:00:00").status_code == 201


def test_rg07_refuse_au_dela_de_2_mois(client, cabinet):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut="2027-02-08T09:00:00")
    assert reponse.status_code == 422
    assert "2 mois" in reponse.json()["detail"]


def test_creneau_passe_refuse(client, cabinet):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut="2026-12-04T09:00:00")
    assert reponse.status_code == 422
    assert "passé" in reponse.json()["detail"]


@pytest.mark.parametrize("debut", ["2026-12-08T09:10:00", "2026-12-08T12:30:00", "2026-12-13T09:00:00"])
def test_creneau_hors_des_horaires_refuse(client, cabinet, debut):
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut=debut)
    assert reponse.status_code == 422
    assert "horaires de consultation" in reponse.json()["detail"]


def test_rg05_creneau_deja_pris_par_un_autre_patient(client, session, cabinet):
    autre = creer_utilisateur(session)
    creer_rendez_vous(session, autre, cabinet["benali"], datetime(2026, 12, 8, 9, 0))
    reponse = reserver(client, cabinet["patient"], cabinet["benali"])
    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Ce créneau vient d'être réservé. Choisissez-en un autre."


def test_rg06_refuse_un_rendez_vous_qui_en_chevauche_un_autre(client, session, cabinet):
    creer_rendez_vous(session, cabinet["patient"], cabinet["tazi"], datetime(2026, 12, 8, 9, 0))  # 09:00-09:45
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut="2026-12-08T09:30:00")
    assert reponse.status_code == 409
    assert "à ce moment-là" in reponse.json()["detail"]
    assert "Dr Nadia Tazi" in reponse.json()["detail"]


def test_rg06_refuse_un_second_rendez_vous_a_venir_chez_le_meme_medecin(client, session, cabinet):
    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 8, 9, 0))
    reponse = reserver(client, cabinet["patient"], cabinet["benali"], debut="2026-12-10T10:00:00")
    assert reponse.status_code == 409
    detail = reponse.json()["detail"]
    assert "déjà un rendez-vous à venir avec Dr Salma Benali" in detail
    assert "mardi 8 décembre à 09:00" in detail


def test_rg06_un_rendez_vous_annule_ou_passe_ne_bloque_pas(client, session, cabinet):
    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 9, 9, 0), StatutRendezVous.ANNULE)
    creer_rendez_vous(session, cabinet["patient"], cabinet["benali"], datetime(2026, 12, 4, 9, 0))  # vendredi passé
    assert reserver(client, cabinet["patient"], cabinet["benali"]).status_code == 201


def test_rg06_un_autre_patient_peut_reserver_chez_le_meme_medecin(client, session, cabinet):
    autre = creer_utilisateur(session)
    creer_rendez_vous(session, autre, cabinet["benali"], datetime(2026, 12, 8, 10, 0))
    assert reserver(client, cabinet["patient"], cabinet["benali"]).status_code == 201


def test_medecin_inconnu_ou_desactive(client, session, cabinet):
    desactive = creer_medecin(session, "Omar", "Berrada", horaires=SEMAINE, actif=False)
    reponse = client.post(
        "/rendez-vous",
        headers=entetes(cabinet["patient"]),
        json={"medecin_id": 999, "debut": MARDI_9H, "motif": "Contrôle"},
    )
    assert reponse.status_code == 404
    assert reserver(client, cabinet["patient"], desactive).status_code == 404
