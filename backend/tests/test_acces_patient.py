"""Filtrage des données par propriétaire (US04, BNF02)."""

from datetime import datetime

import pytest
from fastapi import HTTPException

from app.core.acces import exiger_acces_patient, peut_consulter_patient
from app.models import CodeRole, RendezVous
from app.repositories.rendez_vous_repository import RendezVousRepository
from tests.utilitaires import creer_medecin, creer_utilisateur


@pytest.fixture
def deux_patients_et_leurs_rendez_vous(session):
    medecin = creer_medecin(session)
    sara = creer_utilisateur(session, CodeRole.PATIENT, prenom="Sara")
    hamza = creer_utilisateur(session, CodeRole.PATIENT, prenom="Hamza")
    for heure, compte in ((9, sara), (10, hamza), (11, sara)):
        session.add(
            RendezVous(
                patient=compte.patient,
                medecin=medecin,
                date_heure=datetime(2026, 12, 9, heure),
                duree_minutes=30,
                motif="Consultation",
                cree_par=compte,
            )
        )
    session.commit()
    return sara, hamza


def test_un_patient_ne_liste_que_ses_rendez_vous(session, deux_patients_et_leurs_rendez_vous):
    sara, _ = deux_patients_et_leurs_rendez_vous

    rendez_vous = RendezVousRepository(session).lister_pour_patient(sara.patient.id)

    assert [r.date_heure.hour for r in rendez_vous] == [9, 11]
    assert {r.patient_id for r in rendez_vous} == {sara.patient.id}


def test_le_rendez_vous_d_un_autre_patient_est_introuvable(session, deux_patients_et_leurs_rendez_vous):
    sara, hamza = deux_patients_et_leurs_rendez_vous
    rendez_vous_de_hamza = RendezVousRepository(session).lister_pour_patient(hamza.patient.id)[0]

    assert RendezVousRepository(session).par_id_pour_patient(rendez_vous_de_hamza.id, sara.patient.id) is None


def test_regles_d_acces_au_dossier_patient(session):
    sara = creer_utilisateur(session, CodeRole.PATIENT)
    hamza = creer_utilisateur(session, CodeRole.PATIENT)
    secretaire = creer_utilisateur(session, CodeRole.SECRETAIRE)
    medecin = creer_utilisateur(session, CodeRole.MEDECIN)
    admin = creer_utilisateur(session, CodeRole.ADMIN)

    assert peut_consulter_patient(sara, sara.patient.id)
    assert not peut_consulter_patient(sara, hamza.patient.id)
    assert peut_consulter_patient(secretaire, hamza.patient.id)
    assert not peut_consulter_patient(medecin, hamza.patient.id)
    assert not peut_consulter_patient(admin, hamza.patient.id)


def test_acces_refuse_leve_une_erreur_403(session):
    sara = creer_utilisateur(session, CodeRole.PATIENT)
    hamza = creer_utilisateur(session, CodeRole.PATIENT)

    with pytest.raises(HTTPException) as erreur:
        exiger_acces_patient(sara, hamza.patient.id)
    assert erreur.value.status_code == 403
