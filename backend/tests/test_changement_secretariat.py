"""US23 · Le secrétariat déplace ou annule un rendez-vous à la demande du patient (BF17).

Tout rendez-vous à venir, jusqu'à son début : pas de RG08 (3 heures, en ligne) ni de délai de 4 heures pour le
nouveau créneau ; RG05, RG06, RG09 et RG12 s'appliquent ; la secrétaire est l'auteur dans le journal (BNF13).
Heure de la clinique figée au lundi 7 décembre 2026, 08:00.
"""

from datetime import datetime, time

import pytest
from sqlalchemy import select

from app.models import ActionAudit, CodeRole, JournalAudit, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    secretaire = creer_utilisateur(session, CodeRole.SECRETAIRE, prenom="Khadija", nom="Naciri")
    benali = creer_medecin(session, "Salma", "Benali", horaires=SEMAINE, duree=30)
    sara = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    dans_2_heures = creer_rendez_vous(session, sara, benali, datetime(2026, 12, 7, 10, 0))  # RG08 pour Sara
    return {
        "secretaire": secretaire,
        "entetes": entetes(secretaire),
        "benali": benali,
        "sara": sara,
        "rendez_vous": dans_2_heures,
    }


def deplacer(client, cabinet, debut, rendez_vous=None):
    rendez_vous = rendez_vous or cabinet["rendez_vous"]
    return client.patch(
        f"/secretariat/rendez-vous/{rendez_vous.id}/creneau", json={"debut": debut}, headers=cabinet["entetes"]
    )


def annuler(client, cabinet, rendez_vous=None):
    rendez_vous = rendez_vous or cabinet["rendez_vous"]
    return client.patch(f"/secretariat/rendez-vous/{rendez_vous.id}/annulation", headers=cabinet["entetes"])


def test_annuler_a_moins_de_3_heures_que_le_patient_ne_peut_plus(client, session, cabinet):
    rendez_vous = cabinet["rendez_vous"]
    en_ligne = client.patch(f"/rendez-vous/{rendez_vous.id}/annulation", headers=entetes(cabinet["sara"]))
    assert en_ligne.status_code == 409  # RG08 : le patient appelle le secrétariat

    reponse = annuler(client, cabinet)

    assert reponse.status_code == 200, reponse.text
    assert (reponse.json()["statut"], reponse.json()["modifiable"]) == ("annule", False)
    session.refresh(rendez_vous)
    assert (rendez_vous.statut, rendez_vous.actif) == (StatutRendezVous.ANNULE, None)  # RG09, RG12
    derniere = reponse.json()["journal"][-1]
    assert (derniere["action"], derniere["auteur"]) == ("annulation", "Khadija Naciri")
    creneaux = client.get(f"/medecins/{cabinet['benali'].id}/creneaux", params={"date": "2026-12-08"}).json()
    assert creneaux["creneaux"]  # sans effet sur le reste


def test_deplacer_a_moins_de_4_heures(client, session, cabinet):
    reponse = deplacer(client, cabinet, "2026-12-07T09:00:00")  # dans 1 heure

    assert reponse.status_code == 200, reponse.text
    assert reponse.json()["debut"] == "2026-12-07T09:00:00"
    journal = session.scalars(select(JournalAudit).where(JournalAudit.rendez_vous_id == cabinet["rendez_vous"].id))
    modification = [e for e in journal if e.action == ActionAudit.MODIFICATION]
    assert len(modification) == 1 and modification[0].auteur_id == cabinet["secretaire"].id
    adresse = f"/secretariat/medecins/{cabinet['benali'].id}/creneaux"
    libres = client.get(adresse, params={"date": "2026-12-07"}, headers=cabinet["entetes"]).json()
    heures = [c["debut"][11:16] for c in libres["creneaux"]]
    assert "10:00" in heures and "09:00" not in heures  # ancien créneau libéré, nouveau pris


def test_creneaux_du_secretariat_sans_delai_de_4_heures(client, cabinet):
    medecin_id = cabinet["benali"].id
    public = client.get(f"/medecins/{medecin_id}/creneaux", params={"date": "2026-12-07"}).json()
    secretariat = client.get(
        f"/secretariat/medecins/{medecin_id}/creneaux", params={"date": "2026-12-07"}, headers=cabinet["entetes"]
    ).json()
    assert public["creneaux"] == []  # en ligne : rien avant 12:00, fin des consultations
    assert [c["debut"][11:16] for c in secretariat["creneaux"]] == ["09:00", "09:30", "10:30", "11:00", "11:30"]


@pytest.mark.parametrize(
    ("debut", "statut"),
    [
        ("2026-12-07T10:00:00", 422),  # même heure
        ("2026-12-07T07:30:00", 422),  # passé
        ("2026-12-07T13:00:00", 422),  # hors horaires
    ],
)
def test_nouveau_creneau_invalide(client, cabinet, debut, statut):
    assert deplacer(client, cabinet, debut).status_code == statut


def test_rg05_rg06_s_appliquent(client, session, cabinet):
    hamza = creer_utilisateur(session, prenom="Hamza", nom="Idrissi")
    creer_rendez_vous(session, hamza, cabinet["benali"], datetime(2026, 12, 7, 9, 0))
    tazi = creer_medecin(session, "Nadia", "Tazi", horaires=SEMAINE)
    creer_rendez_vous(session, cabinet["sara"], tazi, datetime(2026, 12, 7, 11, 0))

    assert deplacer(client, cabinet, "2026-12-07T09:00:00").status_code == 409  # RG05
    chevauchement = deplacer(client, cabinet, "2026-12-07T11:00:00")
    assert chevauchement.status_code == 409  # RG06
    assert chevauchement.json()["detail"].startswith("Sara Bennani a déjà un rendez-vous à ce moment-là")


def test_rendez_vous_commence_passe_ou_deja_annule(client, session, cabinet):
    sara, benali = cabinet["sara"], cabinet["benali"]
    commence = creer_rendez_vous(session, sara, benali, datetime(2026, 12, 7, 8, 0))
    annule = creer_rendez_vous(session, sara, benali, datetime(2026, 12, 8, 9, 0), StatutRendezVous.ANNULE)
    assert annuler(client, cabinet, commence).status_code == 409
    assert deplacer(client, cabinet, "2026-12-08T10:00:00", commence).status_code == 409
    assert annuler(client, cabinet, annule).json()["detail"] == "Ce rendez-vous est déjà annulé."
    assert client.patch("/secretariat/rendez-vous/999/annulation", headers=cabinet["entetes"]).status_code == 404


def test_detail_indique_si_le_rendez_vous_est_modifiable(client, session, cabinet):
    passe = creer_rendez_vous(session, cabinet["sara"], cabinet["benali"], datetime(2026, 12, 4, 9, 0))

    def lire(rendez_vous):
        return client.get(f"/secretariat/rendez-vous/{rendez_vous.id}", headers=cabinet["entetes"]).json()

    a_venir = lire(cabinet["rendez_vous"])
    assert (a_venir["modifiable"], a_venir["medecin_id"]) == (True, cabinet["benali"].id)
    assert lire(passe)["modifiable"] is False


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN, CodeRole.ADMIN])
def test_reserve_au_secretariat(client, session, cabinet, role):
    entetes_role = entetes(creer_utilisateur(session, role))
    annulation = f"/secretariat/rendez-vous/{cabinet['rendez_vous'].id}/annulation"
    assert client.patch(annulation, headers=entetes_role).status_code == 403
    adresse = f"/secretariat/medecins/{cabinet['benali'].id}/creneaux"
    assert client.get(adresse, headers=entetes_role).status_code == 403
