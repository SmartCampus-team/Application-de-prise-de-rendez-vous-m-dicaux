"""T11 · Journaliser chaque création, modification et annulation de rendez-vous (BNF13), écrits avant le code (TDD).

Le journal dit qui a fait quoi, et quand, sur chaque rendez-vous : action, auteur, date et heure de la clinique,
ancienne et nouvelle valeur. La trace est écrite dans la même transaction que le changement : si la
réservation échoue, aucune trace n'est écrite. Le secrétariat (et lui seul) lit le journal.
"""

from datetime import datetime, time

import pytest
from sqlalchemy import select

from app.models import ActionAudit, CodeRole, JournalAudit, RendezVous
from app.services.journal_service import JournalService, instantane
from app.services.reservation_service import ReservationService
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    medecin = creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE)
    patient = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    patient.telephone = "0600000001"
    secretaire = creer_utilisateur(session, CodeRole.SECRETAIRE, prenom="Khadija", nom="Naciri")
    session.commit()
    return {"medecin": medecin, "patient": patient, "secretaire": secretaire}


def reserver(client, cabinet, debut="2026-12-08T09:00:00"):
    return client.post(
        "/rendez-vous",
        headers=entetes(cabinet["patient"]),
        json={"medecin_id": cabinet["medecin"].id, "debut": debut, "motif": "Contrôle annuel"},
    )


def journal(session):
    return list(session.scalars(select(JournalAudit).order_by(JournalAudit.id)))


def test_la_reservation_ecrit_une_creation_dans_le_journal(client, session, cabinet):
    reponse = reserver(client, cabinet)
    assert reponse.status_code == 201

    (entree,) = journal(session)
    assert entree.action == ActionAudit.CREATION
    assert entree.rendez_vous_id == reponse.json()["id"]
    assert entree.auteur_id == cabinet["patient"].id
    assert entree.date_heure == MAINTENANT  # heure de la clinique
    assert entree.ancienne_valeur is None
    assert entree.nouvelle_valeur == {
        "medecin_id": cabinet["medecin"].id,
        "date_heure": "2026-12-08T09:00:00",
        "duree_minutes": 30,
        "motif": "Contrôle annuel",
        "statut": "a_venir",
    }


def test_une_reservation_refusee_n_ecrit_rien(client, session, cabinet, monkeypatch):
    autre = creer_utilisateur(session)
    controle_normal = ReservationService.verifier_creneau

    def se_faire_doubler(service, *args, **kwargs):
        controle_normal(service, *args, **kwargs)
        creer_rendez_vous(session, autre, cabinet["medecin"], datetime(2026, 12, 8, 9, 0))

    monkeypatch.setattr(ReservationService, "verifier_creneau", se_faire_doubler)
    assert reserver(client, cabinet).status_code == 409
    session.expire_all()
    assert journal(session) == []  # la trace part avec la transaction annulée


def test_le_service_d_audit_trace_l_ancienne_et_la_nouvelle_valeur(session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["patient"], cabinet["medecin"], datetime(2026, 12, 8, 9, 0))
    avant = instantane(rendez_vous)
    rendez_vous.date_heure = datetime(2026, 12, 10, 10, 0)
    JournalService(session, horloge=lambda: MAINTENANT).enregistrer(
        ActionAudit.MODIFICATION, rendez_vous, cabinet["secretaire"], ancienne=avant
    )
    session.commit()

    (entree,) = journal(session)
    assert entree.auteur_id == cabinet["secretaire"].id
    assert entree.ancienne_valeur["date_heure"] == "2026-12-08T09:00:00"
    assert entree.nouvelle_valeur["date_heure"] == "2026-12-10T10:00:00"


def test_le_secretariat_lit_les_dernieres_actions(client, session, cabinet):
    premier = reserver(client, cabinet).json()["id"]
    autre = creer_utilisateur(session, prenom="Karim", nom="Alaoui")
    client.post(
        "/rendez-vous",
        headers=entetes(autre),
        json={"medecin_id": cabinet["medecin"].id, "debut": "2026-12-09T10:00:00", "motif": "Bilan"},
    )

    reponse = client.get("/secretariat/journal", headers=entetes(cabinet["secretaire"]))

    assert reponse.status_code == 200
    actions = reponse.json()
    assert [a["rendez_vous"]["patient"] for a in actions] == ["Karim Alaoui", "Sara Bennani"]  # la plus récente d'abord
    derniere = actions[1]
    assert derniere["action"] == "creation"
    assert derniere["action_libelle"] == "Création"
    assert derniere["auteur"] == "Sara Bennani"
    assert derniere["auteur_role"] == "patient"
    assert derniere["date_heure"] == "2026-12-07T08:00:00"
    assert derniere["resume"] == "Réservé pour le mardi 8 décembre à 09:00"
    assert derniere["rendez_vous"] | {"id": None} == {
        "id": None,
        "patient": "Sara Bennani",
        "medecin": "Dr Salma Benali",
        "debut": "2026-12-08T09:00:00",
        "statut": "a_venir",
        "statut_libelle": "À venir",
    }
    assert derniere["rendez_vous"]["id"] == premier


def test_le_nombre_d_actions_lues_est_limite(client, session, cabinet):
    reserver(client, cabinet)
    secretaire = entetes(cabinet["secretaire"])
    assert len(client.get("/secretariat/journal", params={"limite": 1}, headers=secretaire).json()) == 1
    assert client.get("/secretariat/journal", params={"limite": 101}, headers=secretaire).status_code == 422


def test_detail_d_un_rendez_vous_avec_son_historique(client, session, cabinet):
    rendez_vous_id = reserver(client, cabinet).json()["id"]
    rendez_vous = session.get(RendezVous, rendez_vous_id)
    avant = instantane(rendez_vous)
    rendez_vous.date_heure = datetime(2026, 12, 10, 10, 0)
    JournalService(session, horloge=lambda: datetime(2026, 12, 7, 9, 15)).enregistrer(
        ActionAudit.MODIFICATION, rendez_vous, cabinet["patient"], ancienne=avant
    )
    session.commit()

    reponse = client.get(f"/secretariat/rendez-vous/{rendez_vous_id}", headers=entetes(cabinet["secretaire"]))

    assert reponse.status_code == 200
    detail = reponse.json()
    assert detail["patient"] == "Sara Bennani"
    assert detail["patient_telephone"] == "0600000001"
    assert detail["medecin"] == "Dr Salma Benali"
    assert detail["motif"] == "Contrôle annuel"
    assert [e["action"] for e in detail["journal"]] == ["creation", "modification"]  # ordre chronologique
    assert detail["journal"][1]["resume"] == "Déplacé du mardi 8 décembre à 09:00 au jeudi 10 décembre à 10:00"


def test_rendez_vous_inconnu(client, cabinet):
    assert client.get("/secretariat/rendez-vous/999", headers=entetes(cabinet["secretaire"])).status_code == 404


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN, CodeRole.ADMIN])
def test_seul_le_secretariat_lit_le_journal(client, session, cabinet, role):
    """L'administrateur n'accède pas aux données de santé (motifs des rendez-vous)."""
    compte = creer_utilisateur(session, role)
    assert client.get("/secretariat/journal", headers=entetes(compte)).status_code == 403
