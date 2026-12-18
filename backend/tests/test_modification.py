"""US16 · Modifier un rendez-vous en choisissant un autre créneau (BF09), écrits avant le code (TDD).

Mêmes règles que la réservation (RG05, RG06, RG07), seulement à plus de 3 heures (RG08). L'ancien créneau
est libéré et le nouveau réservé en une seule opération : si l'un échoue, rien ne change. Tracé (BNF13).
"""

from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import func, select

from app.models import ActionAudit, JournalAudit, RendezVous, StatutRendezVous
from app.services.reservation_service import MESSAGE_CRENEAU_PRIS, ReservationService
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
MARDI_9H = datetime(2026, 12, 8, 9, 0)
JEUDI_10H = "2026-12-10T10:00:00"
SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie")
    benali = creer_medecin(session, "Salma", "Benali", specialites=[cardiologie], horaires=SEMAINE, duree=30)
    tazi = creer_medecin(session, "Nadia", "Tazi", horaires=SEMAINE, duree=45)
    sara = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    rendez_vous = creer_rendez_vous(session, sara, benali, MARDI_9H, motif="Contrôle")
    return {"benali": benali, "tazi": tazi, "sara": sara, "rendez_vous": rendez_vous}


def deplacer(client, patient, rendez_vous_id, debut=JEUDI_10H):
    return client.patch(f"/rendez-vous/{rendez_vous_id}/creneau", headers=entetes(patient), json={"debut": debut})


def lieu_en_base(session, rendez_vous_id):
    session.expire_all()
    rendez_vous = session.get(RendezVous, rendez_vous_id)
    return rendez_vous.date_heure, rendez_vous.statut


def creneaux_libres(client, medecin, jour):
    reponse = client.get(f"/medecins/{medecin.id}/creneaux", params={"date": jour})
    return [c["debut"] for c in reponse.json()["creneaux"]]


def test_deplacer_sur_un_autre_creneau_du_meme_medecin(client, session, cabinet):
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id)

    assert reponse.status_code == 200, reponse.text
    corps = reponse.json()
    assert (corps["id"], corps["debut"], corps["statut"], corps["motif"]) == (
        cabinet["rendez_vous"].id,
        JEUDI_10H,
        "a_venir",
        "Contrôle",
    )
    assert "2026-12-08T09:00:00" in creneaux_libres(client, cabinet["benali"], "2026-12-08")  # ancien libéré
    assert JEUDI_10H not in creneaux_libres(client, cabinet["benali"], "2026-12-10")  # nouveau réservé
    assert session.scalar(select(func.count()).select_from(RendezVous)) == 1  # déplacé, ni copié ni supprimé


def test_bnf13_la_modification_est_tracee(client, session, cabinet):
    deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id)
    (trace,) = session.scalars(select(JournalAudit).where(JournalAudit.action == ActionAudit.MODIFICATION))
    assert trace.auteur_id == cabinet["sara"].id
    assert trace.date_heure == MAINTENANT
    assert trace.ancienne_valeur["date_heure"] == "2026-12-08T09:00:00"
    assert trace.nouvelle_valeur["date_heure"] == JEUDI_10H


def test_rg07_nouveau_creneau_trop_proche_ou_trop_lointain(client, session, cabinet):
    assert deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id, "2026-12-07T11:30:00").status_code == 422
    assert deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id, "2027-02-09T09:00:00").status_code == 422
    assert lieu_en_base(session, cabinet["rendez_vous"].id) == (MARDI_9H, StatutRendezVous.A_VENIR)


def test_rg05_nouveau_creneau_deja_pris(client, session, cabinet):
    creer_rendez_vous(session, creer_utilisateur(session), cabinet["benali"], datetime(2026, 12, 10, 10, 0))
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id)
    assert reponse.status_code == 409
    assert reponse.json()["detail"] == MESSAGE_CRENEAU_PRIS
    assert lieu_en_base(session, cabinet["rendez_vous"].id) == (MARDI_9H, StatutRendezVous.A_VENIR)


def test_rg06_nouveau_creneau_qui_chevauche_un_autre_rendez_vous_du_patient(client, session, cabinet):
    creer_rendez_vous(session, cabinet["sara"], cabinet["tazi"], datetime(2026, 12, 10, 10, 0))  # 10:00-10:45
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id, "2026-12-10T10:30:00")
    assert reponse.status_code == 409
    assert "à ce moment-là" in reponse.json()["detail"]


def test_le_rendez_vous_deplace_ne_se_bloque_pas_lui_meme(client, session, cabinet):
    """Le médecin passe à 20 minutes : 09:20 chevauche l'ancien 09:00-09:30, qui va justement être libéré."""
    cabinet["benali"].duree_creneau_minutes = 20
    session.commit()
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id, "2026-12-08T09:20:00")
    assert reponse.status_code == 200, reponse.text
    assert reponse.json()["fin"] == "2026-12-08T09:40:00"


def test_rg08_impossible_a_moins_de_3_heures(client, session, cabinet):
    proche = creer_rendez_vous(session, cabinet["sara"], cabinet["tazi"], MAINTENANT + timedelta(hours=2, minutes=59))
    reponse = deplacer(client, cabinet["sara"], proche.id)
    assert reponse.status_code == 409
    assert "plus être modifié en ligne" in reponse.json()["detail"]


def test_si_la_base_refuse_le_nouveau_creneau_rien_ne_change(client, session, cabinet, monkeypatch):
    controle_normal = ReservationService.verifier_creneau

    def se_faire_doubler(service, *args, **kwargs):
        controle_normal(service, *args, **kwargs)
        creer_rendez_vous(session, creer_utilisateur(session), cabinet["benali"], datetime(2026, 12, 10, 10, 0))

    monkeypatch.setattr(ReservationService, "verifier_creneau", se_faire_doubler)
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id)

    assert reponse.status_code == 409
    assert lieu_en_base(session, cabinet["rendez_vous"].id) == (MARDI_9H, StatutRendezVous.A_VENIR)
    assert session.scalars(select(JournalAudit).where(JournalAudit.action == ActionAudit.MODIFICATION)).all() == []


def test_meme_creneau_refuse(client, cabinet):
    reponse = deplacer(client, cabinet["sara"], cabinet["rendez_vous"].id, "2026-12-08T09:00:00")
    assert reponse.status_code == 422
    assert "déjà l'heure de votre rendez-vous" in reponse.json()["detail"]


def test_rendez_vous_annule_ou_d_un_autre_patient(client, session, cabinet):
    karim = creer_utilisateur(session)
    assert deplacer(client, karim, cabinet["rendez_vous"].id).status_code == 404
    annule = creer_rendez_vous(
        session, cabinet["sara"], cabinet["tazi"], datetime(2026, 12, 9, 9, 0), StatutRendezVous.ANNULE
    )
    assert deplacer(client, cabinet["sara"], annule.id).json()["detail"] == "Ce rendez-vous est déjà annulé."
