"""US12 · Confirmation de la réservation : relire un rendez-vous du patient et les coordonnées de la clinique."""

from datetime import datetime, time

from app.core.config import settings
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]


def test_le_patient_relit_son_rendez_vous(client, session, figer_maintenant):
    figer_maintenant(datetime(2026, 12, 7, 8, 0))
    cardiologie = creer_specialite(session, "Cardiologie")
    medecin = creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE)
    patient = creer_utilisateur(session)
    rendez_vous = creer_rendez_vous(session, patient, medecin, datetime(2026, 12, 8, 9, 0), motif="Contrôle annuel")

    reponse = client.get(f"/moi/rendez-vous/{rendez_vous.id}", headers=entetes(patient))

    assert reponse.status_code == 200
    assert reponse.json() | {"id": None} == {
        "id": None,
        "medecin_id": medecin.id,
        "medecin": "Dr Salma Benali",
        "specialites": ["Cardiologie"],
        "debut": "2026-12-08T09:00:00",
        "fin": "2026-12-08T09:30:00",
        "duree_minutes": 30,
        "motif": "Contrôle annuel",
        "statut": "a_venir",
        "statut_libelle": "À venir",
        "modifiable": True,  # plus de 3 heures avant le rendez-vous (RG08, US13)
    }


def test_le_rendez_vous_d_un_autre_patient_est_introuvable(client, session):
    medecin = creer_medecin(session, horaires=SEMAINE)
    sara, karim = creer_utilisateur(session), creer_utilisateur(session)
    rendez_vous = creer_rendez_vous(session, sara, medecin, datetime(2026, 12, 8, 9, 0))

    assert client.get(f"/moi/rendez-vous/{rendez_vous.id}", headers=entetes(karim)).status_code == 404
    assert client.get("/moi/rendez-vous/999", headers=entetes(sara)).status_code == 404


def test_coordonnees_de_la_clinique(client):
    reponse = client.get("/clinique")
    assert reponse.status_code == 200
    assert reponse.json() == {
        "nom": settings.clinique_nom,
        "adresse": settings.clinique_adresse,
        "telephone": settings.clinique_telephone,
    }
    assert reponse.json()["nom"]  # valeurs de backend/.env, ou valeurs fictives par défaut
