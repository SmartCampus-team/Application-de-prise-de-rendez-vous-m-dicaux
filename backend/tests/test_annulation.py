"""US15 · Annuler un rendez-vous (BF10), écrits avant le code (TDD : RG08, RG09, RG12, BNF13).

RG08 : annulation en ligne seulement s'il reste plus de 3 heures. RG09 : le créneau redevient libre
aussitôt. RG12 : le rendez-vous n'est pas supprimé, il passe « Annulé ». BNF13 : l'annulation est tracée.
"""

from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import select

from app.models import ActionAudit, JournalAudit, RendezVous, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
MARDI_9H = datetime(2026, 12, 8, 9, 0)
SEMAINE = [(jour, time(8), time(18)) for jour in range(7)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    medecin = creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE)
    sara = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    return {"medecin": medecin, "sara": sara}


def annuler(client, patient, rendez_vous_id):
    return client.patch(f"/rendez-vous/{rendez_vous_id}/annulation", headers=entetes(patient))


def test_annuler_un_rendez_vous(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H)

    reponse = annuler(client, cabinet["sara"], rendez_vous.id)

    assert reponse.status_code == 200, reponse.text
    assert reponse.json()["statut"] == "annule"
    assert reponse.json()["statut_libelle"] == "Annulé"
    assert reponse.json()["modifiable"] is False
    session.expire_all()
    en_base = session.get(RendezVous, rendez_vous.id)
    assert (en_base.statut, en_base.actif) == (StatutRendezVous.ANNULE, None)


def test_rg09_le_creneau_redevient_disponible_aussitot(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H)
    assert annuler(client, cabinet["sara"], rendez_vous.id).status_code == 200

    creneaux = client.get(f"/medecins/{cabinet['medecin'].id}/creneaux", params={"date": "2026-12-08"}).json()
    assert "2026-12-08T09:00:00" in [c["debut"] for c in creneaux["creneaux"]]

    karim = creer_utilisateur(session, prenom="Karim")
    reponse = client.post(
        "/rendez-vous",
        headers=entetes(karim),
        json={"medecin_id": cabinet["medecin"].id, "debut": "2026-12-08T09:00:00", "motif": "Bilan"},
    )
    assert reponse.status_code == 201


def test_rg12_le_rendez_vous_annule_reste_dans_l_historique(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H)
    annuler(client, cabinet["sara"], rendez_vous.id)
    historique = client.get(
        "/moi/rendez-vous", params={"periode": "historique"}, headers=entetes(cabinet["sara"])
    ).json()
    assert [(r["id"], r["statut"]) for r in historique] == [(rendez_vous.id, "annule")]


@pytest.mark.parametrize(
    ("ecart", "attendu"),
    [(timedelta(hours=3, minutes=1), 200), (timedelta(hours=3), 409), (timedelta(hours=2, minutes=59), 409)],
)
def test_rg08_annulation_possible_a_3h01_refusee_a_2h59(client, session, cabinet, ecart, attendu):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MAINTENANT + ecart)
    reponse = annuler(client, cabinet["sara"], rendez_vous.id)
    assert reponse.status_code == attendu
    if attendu == 409:
        assert "Moins de 3 heures avant le rendez-vous" in reponse.json()["detail"]
        assert "secrétariat" in reponse.json()["detail"]


def test_bnf13_l_annulation_est_tracee_avec_son_auteur(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H)
    annuler(client, cabinet["sara"], rendez_vous.id)

    (trace,) = session.scalars(select(JournalAudit).where(JournalAudit.action == ActionAudit.ANNULATION))
    assert trace.rendez_vous_id == rendez_vous.id
    assert trace.auteur_id == cabinet["sara"].id
    assert trace.date_heure == MAINTENANT
    assert trace.ancienne_valeur["statut"] == "a_venir"
    assert trace.nouvelle_valeur["statut"] == "annule"


def test_un_refus_n_ecrit_rien_dans_le_journal(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MAINTENANT + timedelta(hours=2))
    assert annuler(client, cabinet["sara"], rendez_vous.id).status_code == 409
    assert session.scalars(select(JournalAudit)).all() == []
    session.expire_all()
    assert session.get(RendezVous, rendez_vous.id).statut == StatutRendezVous.A_VENIR


def test_un_rendez_vous_deja_annule(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H, StatutRendezVous.ANNULE)
    reponse = annuler(client, cabinet["sara"], rendez_vous.id)
    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Ce rendez-vous est déjà annulé."


def test_un_rendez_vous_passe(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], datetime(2026, 12, 4, 9, 0))
    reponse = annuler(client, cabinet["sara"], rendez_vous.id)
    assert reponse.status_code == 409
    assert "passé" in reponse.json()["detail"]


def test_le_rendez_vous_d_un_autre_patient_est_introuvable(client, session, cabinet):
    rendez_vous = creer_rendez_vous(session, cabinet["sara"], cabinet["medecin"], MARDI_9H)
    karim = creer_utilisateur(session)
    assert annuler(client, karim, rendez_vous.id).status_code == 404
    session.expire_all()
    assert session.get(RendezVous, rendez_vous.id).statut == StatutRendezVous.A_VENIR
