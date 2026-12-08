"""Contrainte anti-double réservation (RG05, BNF06), garantie par la base elle-même."""

from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import CodeRole, Medecin, Patient, RendezVous, Role, StatutRendezVous, Utilisateur

CRENEAU = datetime(2026, 12, 2, 10, 30)


@pytest.fixture
def donnees(session):
    role_patient = Role(code=CodeRole.PATIENT, libelle="Patient")
    role_medecin = Role(code=CodeRole.MEDECIN, libelle="Médecin")
    patients = [
        Patient(
            utilisateur=Utilisateur(
                email=f"patient{i}@atlas-sante.test", mot_de_passe_hash="x", nom="Test", prenom=f"P{i}", role=role_patient
            )
        )
        for i in (1, 2)
    ]
    medecin = Medecin(
        utilisateur=Utilisateur(
            email="medecin@atlas-sante.test", mot_de_passe_hash="x", nom="Benali", prenom="Salma", role=role_medecin
        )
    )
    session.add_all([*patients, medecin])
    session.commit()
    return patients, medecin


def reserver(session, patient, medecin, date_heure=CRENEAU):
    rendez_vous = RendezVous(
        patient=patient,
        medecin=medecin,
        date_heure=date_heure,
        duree_minutes=30,
        motif="Consultation",
        cree_par=patient.utilisateur,
    )
    session.add(rendez_vous)
    session.commit()
    return rendez_vous


def test_un_rendez_vous_reserve_est_actif_et_a_venir(session, donnees):
    (patient, _), medecin = donnees

    rendez_vous = reserver(session, patient, medecin)

    assert rendez_vous.statut == StatutRendezVous.A_VENIR
    assert rendez_vous.actif is True


def test_deux_rendez_vous_actifs_sur_le_meme_creneau_sont_refuses(session, donnees):
    (patient_1, patient_2), medecin = donnees
    reserver(session, patient_1, medecin)

    with pytest.raises(IntegrityError):
        reserver(session, patient_2, medecin)


def test_le_meme_creneau_chez_deux_medecins_differents_est_autorise(session, donnees):
    (patient_1, patient_2), medecin = donnees
    autre_medecin = Medecin(
        utilisateur=Utilisateur(
            email="medecin2@atlas-sante.test", mot_de_passe_hash="x", nom="Tazi", prenom="Nadia", role=medecin.utilisateur.role
        )
    )
    session.add(autre_medecin)
    session.commit()

    reserver(session, patient_1, medecin)
    reserver(session, patient_2, autre_medecin)


def test_annuler_libere_le_creneau(session, donnees):
    (patient_1, patient_2), medecin = donnees
    premier = reserver(session, patient_1, medecin)

    premier.statut = StatutRendezVous.ANNULE
    session.commit()
    second = reserver(session, patient_2, medecin)

    assert premier.actif is None
    assert second.actif is True


def test_plusieurs_rendez_vous_annules_peuvent_partager_un_creneau(session, donnees):
    (patient_1, patient_2), medecin = donnees
    for patient in (patient_1, patient_2):
        rendez_vous = reserver(session, patient, medecin)
        rendez_vous.statut = StatutRendezVous.ANNULE
        session.commit()

    assert session.query(RendezVous).count() == 2


def test_un_rendez_vous_annule_ne_peut_pas_rester_actif(session, donnees):
    (patient, _), medecin = donnees
    rendez_vous = reserver(session, patient, medecin)
    rendez_vous.statut = StatutRendezVous.ANNULE
    rendez_vous.actif = True  # contourne la synchronisation automatique

    with pytest.raises(IntegrityError):
        session.commit()
