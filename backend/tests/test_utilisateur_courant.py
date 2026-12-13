"""Dépendance get_utilisateur_courant, testée à travers GET /auth/moi (US02)."""

from datetime import UTC, datetime, timedelta

import jwt

from app.core.security import creer_jeton
from app.models import CodeRole
from tests.utilitaires import creer_utilisateur, entetes


def test_jeton_valide_renvoie_le_compte_connecte(client, session):
    medecin = creer_utilisateur(session, CodeRole.MEDECIN, prenom="Salma", nom="Benali")

    reponse = client.get("/auth/moi", headers=entetes(medecin))

    assert reponse.status_code == 200
    assert reponse.json()["role"] == "medecin"
    assert reponse.json()["nom"] == "Benali"


def test_sans_jeton_la_route_repond_401(client):
    reponse = client.get("/auth/moi")

    assert reponse.status_code == 401
    assert reponse.headers["www-authenticate"] == "Bearer"


def test_jeton_falsifie_refuse(client, session):
    compte = creer_utilisateur(session)
    faux = jwt.encode({"sub": str(compte.id), "exp": datetime.now(UTC) + timedelta(hours=1)}, "une-autre-cle" * 4)

    assert client.get("/auth/moi", headers={"Authorization": f"Bearer {faux}"}).status_code == 401


def test_jeton_expire_refuse(client, session):
    compte = creer_utilisateur(session)
    jeton, _ = creer_jeton(compte.id, "patient", maintenant=datetime.now(UTC) - timedelta(days=1))

    assert client.get("/auth/moi", headers={"Authorization": f"Bearer {jeton}"}).status_code == 401


def test_compte_desactive_apres_la_connexion_refuse(client, session):
    compte = creer_utilisateur(session)
    en_tetes = entetes(compte)
    compte.actif = False
    session.commit()

    assert client.get("/auth/moi", headers=en_tetes).status_code == 401


def test_jeton_d_un_compte_supprime_refuse(client):
    jeton, _ = creer_jeton(9999, "patient")

    assert client.get("/auth/moi", headers={"Authorization": f"Bearer {jeton}"}).status_code == 401
