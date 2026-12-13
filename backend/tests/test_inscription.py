"""POST /auth/register : création d'un compte patient (US01, BF01, BNF01, BNF04, RG01)."""

import pytest
from sqlalchemy import select

from app.core.security import verifier_mot_de_passe
from app.models import CodeRole, Patient, Utilisateur
from tests.utilitaires import creer_utilisateur

DEMANDE = {
    "prenom": "Sara",
    "nom": "Bennani",
    "email": "Sara.Bennani@Exemple.ma",
    "telephone": "06 12 34 56 78",
    "mot_de_passe": "Rendezvous2026",
    "confirmation_mot_de_passe": "Rendezvous2026",
    "consentement": True,
}


def inscrire(client, **modifications):
    return client.post("/auth/register", json={**DEMANDE, **modifications})


def champs_en_erreur(reponse) -> set[str]:
    return {erreur["loc"][-1] for erreur in reponse.json()["detail"]}


def test_inscription_cree_le_compte_et_connecte_le_patient(client, session):
    reponse = inscrire(client)

    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["access_token"]
    assert corps["utilisateur"]["role"] == "patient"
    assert corps["utilisateur"]["email"] == "sara.bennani@exemple.ma"

    compte = session.scalar(select(Utilisateur).where(Utilisateur.email == "sara.bennani@exemple.ma"))
    assert compte.telephone == "0612345678"
    assert compte.patient.consentement_donnees_le is not None


def test_le_mot_de_passe_est_hache_avec_bcrypt(client, session):
    inscrire(client)

    compte = session.scalar(select(Utilisateur).where(Utilisateur.email == "sara.bennani@exemple.ma"))
    assert compte.mot_de_passe_hash != DEMANDE["mot_de_passe"]
    assert compte.mot_de_passe_hash.startswith("$2b$")
    assert verifier_mot_de_passe(DEMANDE["mot_de_passe"], compte.mot_de_passe_hash)


def test_une_adresse_deja_utilisee_est_refusee(client, session):
    creer_utilisateur(session, CodeRole.PATIENT, email="sara.bennani@exemple.ma")

    reponse = inscrire(client)

    assert reponse.status_code == 409
    assert reponse.json() == {"detail": "Un compte existe déjà avec cette adresse e-mail."}
    assert session.query(Patient).count() == 1


@pytest.mark.parametrize(
    ("modification", "champ"),
    [
        ({"mot_de_passe": "court12", "confirmation_mot_de_passe": "court12"}, "mot_de_passe"),
        ({"confirmation_mot_de_passe": "Autre2026xx"}, "confirmation_mot_de_passe"),
        ({"consentement": False}, "consentement"),
        ({"email": "sara-sans-arobase"}, "email"),
        ({"telephone": "12345"}, "telephone"),
        ({"prenom": "   "}, "prenom"),
    ],
)
def test_champs_invalides(client, session, modification, champ):
    reponse = inscrire(client, **modification)

    assert reponse.status_code == 422
    assert champ in champs_en_erreur(reponse)
    assert session.query(Utilisateur).count() == 0


def test_telephone_au_format_international_accepte(client, session):
    assert inscrire(client, telephone="+212 6 12 34 56 78").status_code == 201

    compte = session.scalar(select(Utilisateur))
    assert compte.telephone == "0612345678"


def test_le_patient_peut_se_connecter_apres_inscription(client):
    inscrire(client)

    connexion = client.post(
        "/auth/login", json={"email": "sara.bennani@exemple.ma", "mot_de_passe": DEMANDE["mot_de_passe"]}
    )

    assert connexion.status_code == 200
