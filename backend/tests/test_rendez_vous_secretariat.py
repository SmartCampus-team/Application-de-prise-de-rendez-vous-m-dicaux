"""US22 · Le secrétariat prend un rendez-vous pour un patient qui appelle.

Décisions du Product Owner : fiche patient sans mot de passe pour un nouveau patient ; le secrétariat réserve
jusqu'au début du créneau (le délai de 4 heures de RG07 ne vaut que pour la réservation en ligne) ; RG05 et
RG06 s'appliquent ; l'auteur du rendez-vous est la secrétaire (BNF13).
Heure de la clinique figée au lundi 7 décembre 2026, 08:00.
"""

from datetime import datetime, time

import pytest
from sqlalchemy import select

from app.models import ActionAudit, CodeRole, JournalAudit, RendezVous, Utilisateur
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 7, 8, 0)  # lundi
SEMAINE = [(jour, time(9), time(12)) for jour in range(5)]
FICHE = {
    "prenom": "Fatima",
    "nom": "Ouali",
    "email": "fatima.ouali@exemple.ma",
    "telephone": "06 55 44 33 22",
    "consentement": True,
}


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    secretaire = creer_utilisateur(session, CodeRole.SECRETAIRE, prenom="Khadija", nom="Naciri")
    return {
        "benali": creer_medecin(session, "Salma", "Benali", horaires=SEMAINE, duree=30),
        "tazi": creer_medecin(session, "Nadia", "Tazi", horaires=SEMAINE, duree=30),
        "sara": creer_utilisateur(session, prenom="Sara", nom="Bennani"),
        "secretaire": secretaire,
        "entetes": entetes(secretaire),
    }


def creer_fiche(client, cabinet, **champs):
    return client.post("/secretariat/patients", json={**FICHE, **champs}, headers=cabinet["entetes"])


def reserver(client, cabinet, patient_id, medecin, debut="2026-12-07T09:00:00", motif="Fièvre depuis hier"):
    corps = {"patient_id": patient_id, "medecin_id": medecin.id, "debut": debut, "motif": motif}
    return client.post("/secretariat/rendez-vous", json=corps, headers=cabinet["entetes"])


def test_fiche_sans_mot_de_passe(client, session, cabinet):
    reponse = creer_fiche(client, cabinet)

    assert reponse.status_code == 201
    assert (reponse.json()["telephone"], reponse.json()["compte_en_ligne"]) == ("0655443322", False)
    compte = session.scalar(select(Utilisateur).where(Utilisateur.email == "fatima.ouali@exemple.ma"))
    assert compte.mot_de_passe_hash is None
    assert compte.patient.consentement_donnees_le == MAINTENANT  # BNF04 : accord donné au téléphone
    for mot_de_passe in ("", "mot-de-passe-fictif", "AtlasSante2026!"):  # personne ne peut s'y connecter
        connexion = client.post("/auth/login", json={"email": "fatima.ouali@exemple.ma", "mot_de_passe": mot_de_passe})
        assert connexion.status_code in (401, 422)


def test_fiche_adresse_deja_utilisee_ou_sans_consentement(client, cabinet):
    assert creer_fiche(client, cabinet, email=cabinet["sara"].email.upper()).status_code == 409
    assert creer_fiche(client, cabinet, consentement=False).status_code == 422
    assert creer_fiche(client, cabinet, telephone="").status_code == 422  # indispensable pour rappeler le patient


def test_reserver_a_moins_de_4_heures_auteur_secretaire(client, session, cabinet):
    sara = cabinet["sara"]

    reponse = reserver(client, cabinet, sara.patient.id, cabinet["benali"])  # dans 1 heure

    assert reponse.status_code == 201, reponse.text
    assert (reponse.json()["patient"], reponse.json()["medecin"]) == ("Sara Bennani", "Dr Salma Benali")
    rendez_vous = session.get(RendezVous, reponse.json()["id"])
    assert rendez_vous.cree_par_id == cabinet["secretaire"].id  # BNF13
    journal = session.scalar(select(JournalAudit).where(JournalAudit.rendez_vous_id == rendez_vous.id))
    assert (journal.action, journal.auteur_id) == (ActionAudit.CREATION, cabinet["secretaire"].id)
    mes_rendez_vous = client.get("/moi/rendez-vous", headers=entetes(sara)).json()
    assert [r["id"] for r in mes_rendez_vous] == [rendez_vous.id]  # le patient le voit dans son espace


def test_le_patient_reste_soumis_au_delai_de_4_heures(client, cabinet):
    corps = {"medecin_id": cabinet["benali"].id, "debut": "2026-12-07T09:00:00", "motif": "Fièvre"}
    assert client.post("/rendez-vous", json=corps, headers=entetes(cabinet["sara"])).status_code == 422


@pytest.mark.parametrize(
    ("debut", "statut"),
    [
        ("2026-12-07T08:00:00", 422),  # déjà commencé
        ("2026-12-07T07:30:00", 422),  # passé
        ("2026-12-07T12:00:00", 422),  # hors horaires
        ("2027-02-08T09:00:00", 422),  # au-delà de 2 mois
    ],
)
def test_creneau_passe_hors_horaires_ou_trop_loin(client, cabinet, debut, statut):
    assert reserver(client, cabinet, cabinet["sara"].patient.id, cabinet["benali"], debut).status_code == statut


def test_rg05_creneau_deja_pris(client, session, cabinet):
    autre = creer_utilisateur(session, prenom="Hamza", nom="Idrissi")
    creer_rendez_vous(session, autre, cabinet["benali"], datetime(2026, 12, 7, 9, 0))
    reponse = reserver(client, cabinet, cabinet["sara"].patient.id, cabinet["benali"])
    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Ce créneau vient d'être réservé. Choisissez-en un autre."


def test_rg06_message_au_nom_du_patient(client, session, cabinet):
    sara = cabinet["sara"]
    creer_rendez_vous(session, sara, cabinet["tazi"], datetime(2026, 12, 7, 9, 0))

    meme_heure = reserver(client, cabinet, sara.patient.id, cabinet["benali"])
    meme_medecin = reserver(client, cabinet, sara.patient.id, cabinet["tazi"], "2026-12-08T10:00:00")

    assert meme_heure.status_code == meme_medecin.status_code == 409
    assert meme_heure.json()["detail"].startswith("Sara Bennani a déjà un rendez-vous à ce moment-là : Dr Nadia Tazi")
    assert meme_medecin.json()["detail"].startswith("Sara Bennani a déjà un rendez-vous à venir avec Dr Nadia Tazi")


def test_patient_ou_medecin_introuvable(client, cabinet):
    assert reserver(client, cabinet, 999, cabinet["benali"]).status_code == 404
    corps = {"patient_id": cabinet["sara"].patient.id, "medecin_id": 999, "debut": "2026-12-07T09:00:00", "motif": "x"}
    assert client.post("/secretariat/rendez-vous", json=corps, headers=cabinet["entetes"]).status_code == 404


def test_rendez_vous_pour_une_fiche_puis_compte_en_ligne(client, cabinet):
    fiche = creer_fiche(client, cabinet).json()
    rendez_vous = reserver(client, cabinet, fiche["id"], cabinet["benali"]).json()
    inscription = {
        "prenom": "Fatima",
        "nom": "Ouali",
        "email": "Fatima.Ouali@exemple.ma",
        "mot_de_passe": "Rendezvous2026",
        "confirmation_mot_de_passe": "Rendezvous2026",
        "consentement": True,
    }

    autre_numero = client.post("/auth/register", json={**inscription, "telephone": "0611111111"})
    assert autre_numero.status_code == 409
    assert "numéro de téléphone donné au secrétariat" in autre_numero.json()["detail"]

    meme_numero = client.post("/auth/register", json={**inscription, "telephone": "+212 655 443 322"})
    assert meme_numero.status_code == 201
    jeton = {"Authorization": f"Bearer {meme_numero.json()['access_token']}"}
    assert [r["id"] for r in client.get("/moi/rendez-vous", headers=jeton).json()] == [rendez_vous["id"]]

    encore = client.post("/auth/register", json={**inscription, "telephone": "0655443322"})
    assert encore.json() == {"detail": "Un compte existe déjà avec cette adresse e-mail."}  # RG01, une seule fois


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN, CodeRole.ADMIN])
def test_reserve_au_secretariat(client, session, cabinet, role):
    entetes_role = entetes(creer_utilisateur(session, role))
    assert client.post("/secretariat/patients", json=FICHE, headers=entetes_role).status_code == 403
    corps = {"patient_id": 1, "medecin_id": cabinet["benali"].id, "debut": "2026-12-07T09:00:00", "motif": "x"}
    assert client.post("/secretariat/rendez-vous", json=corps, headers=entetes_role).status_code == 403
