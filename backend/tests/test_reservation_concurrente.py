"""US11 · Empêcher toute double réservation simultanée (BNF06), écrits avant le code (TDD).

Deux patients voient le même créneau libre et valident au même instant : les deux passent les contrôles
de US10, puis tentent d'enregistrer. La contrainte UNIQUE (medecin_id, date_heure, actif) de la base
(SC-18) n'en laisse passer qu'un ; l'autre reçoit 409 « Ce créneau vient d'être réservé ».
"""

import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models import RendezVous, Utilisateur
from app.schemas.rendez_vous import DemandeReservation
from app.services.reservation_service import MESSAGE_CRENEAU_PRIS, ReservationRefusee, ReservationService
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
CRENEAU = datetime(2026, 12, 8, 9, 0)  # mardi 09:00
SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]


def actifs_sur_le_creneau(session, medecin_id):
    requete = select(RendezVous).where(
        RendezVous.medecin_id == medecin_id, RendezVous.date_heure == CRENEAU, RendezVous.actif.is_(True)
    )
    return list(session.scalars(requete))


def test_la_base_departage_deux_validations_simultanees(client, session, figer_maintenant, monkeypatch):
    """Le concurrent enregistre juste après nos contrôles : la base refuse le second, l'API répond 409."""
    figer_maintenant(MAINTENANT)
    medecin = creer_medecin(session, horaires=SEMAINE)
    sara, karim = creer_utilisateur(session, prenom="Sara"), creer_utilisateur(session, prenom="Karim")
    controle_normal = ReservationService.verifier_creneau

    def controler_puis_se_faire_doubler(service, *args, **kwargs):
        controle_normal(service, *args, **kwargs)  # le créneau est libre…
        creer_rendez_vous(session, karim, medecin, CRENEAU)  # … mais Karim valide au même instant

    monkeypatch.setattr(ReservationService, "verifier_creneau", controler_puis_se_faire_doubler)
    reponse = client.post(
        "/rendez-vous",
        headers=entetes(sara),
        json={"medecin_id": medecin.id, "debut": CRENEAU.isoformat(), "motif": "Contrôle"},
    )

    assert reponse.status_code == 409
    assert reponse.json()["detail"] == MESSAGE_CRENEAU_PRIS
    session.expire_all()
    gagnants = actifs_sur_le_creneau(session, medecin.id)
    assert [r.patient_id for r in gagnants] == [karim.patient.id]


@pytest.fixture
def base_partagee(tmp_path):
    """Vraie base SQLite sur disque, ouverte par plusieurs connexions en même temps (une par patient)."""
    moteur = create_engine(
        f"sqlite:///{tmp_path / 'concurrence.db'}", connect_args={"check_same_thread": False, "timeout": 30}
    )
    Base.metadata.create_all(moteur)
    yield moteur
    moteur.dispose()


def test_cinq_patients_valident_en_parallele_un_seul_obtient_le_creneau(base_partagee, monkeypatch):
    with Session(base_partagee) as preparation:
        medecin_id = creer_medecin(preparation, horaires=SEMAINE).id
        patients = [creer_utilisateur(preparation, prenom=f"Patient{i}").id for i in range(5)]

    depart = threading.Barrier(len(patients))
    controle_normal = ReservationService.verifier_creneau

    def controler_puis_attendre_les_autres(service, *args, **kwargs):
        controle_normal(service, *args, **kwargs)
        depart.wait(timeout=10)  # tous ont vu le créneau libre ; ils enregistrent ensemble

    monkeypatch.setattr(ReservationService, "verifier_creneau", controler_puis_attendre_les_autres)

    def reserver(utilisateur_id):
        with Session(base_partagee) as session:
            service = ReservationService(session, horloge=lambda: MAINTENANT)
            demande = DemandeReservation(medecin_id=medecin_id, debut=CRENEAU, motif="Contrôle")
            try:
                service.reserver(session.get(Utilisateur, utilisateur_id), demande)
                return "réservé"
            except ReservationRefusee as refus:
                return refus.statut

    with ThreadPoolExecutor(max_workers=len(patients)) as executeur:
        resultats = list(executeur.map(reserver, patients))

    assert resultats.count("réservé") == 1
    assert sorted(r for r in resultats if r != "réservé") == [409, 409, 409, 409]
    with Session(base_partagee) as verification:
        assert len(actifs_sur_le_creneau(verification, medecin_id)) == 1
