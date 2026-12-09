"""POST /auth/login (US02, BF02)."""

import jwt
import pytest

from app.core.config import get_settings
from app.models import CodeRole
from tests.utilitaires import MOT_DE_PASSE, creer_utilisateur


def connexion(client, email, mot_de_passe=MOT_DE_PASSE):
    return client.post("/auth/login", json={"email": email, "mot_de_passe": mot_de_passe})


def test_connexion_reussie_renvoie_un_jeton_et_l_utilisateur(client, session):
    compte = creer_utilisateur(session, CodeRole.PATIENT, email="sara@atlas-sante.test", prenom="Sara")

    reponse = connexion(client, "sara@atlas-sante.test")

    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["token_type"] == "bearer"
    assert corps["utilisateur"] == {
        "id": compte.id,
        "email": "sara@atlas-sante.test",
        "prenom": "Sara",
        "nom": "Utilisateur",
        "role": "patient",
    }
    contenu = jwt.decode(corps["access_token"], get_settings().jwt_cle_secrete, algorithms=["HS256"])
    assert contenu["sub"] == str(compte.id)
    assert contenu["role"] == "patient"


def test_le_jeton_a_une_duree_limitee(client, session):
    creer_utilisateur(session, email="duree@atlas-sante.test")

    contenu = jwt.decode(
        connexion(client, "duree@atlas-sante.test").json()["access_token"],
        get_settings().jwt_cle_secrete,
        algorithms=["HS256"],
    )

    assert contenu["exp"] - contenu["iat"] == get_settings().jwt_duree_minutes * 60


def test_l_email_ne_tient_pas_compte_des_majuscules(client, session):
    creer_utilisateur(session, email="karim@atlas-sante.test")

    assert connexion(client, "  Karim@Atlas-Sante.TEST ".strip()).status_code == 200


def test_mauvais_mot_de_passe_et_email_inconnu_ont_le_meme_message(client, session):
    creer_utilisateur(session, email="nadia@atlas-sante.test")

    mauvais_mot_de_passe = connexion(client, "nadia@atlas-sante.test", "faux-mot-de-passe")
    email_inconnu = connexion(client, "inconnu@atlas-sante.test")

    assert mauvais_mot_de_passe.status_code == email_inconnu.status_code == 401
    assert mauvais_mot_de_passe.json() == email_inconnu.json() == {"detail": "E-mail ou mot de passe incorrect."}


def test_un_compte_desactive_ne_peut_pas_se_connecter(client, session):
    creer_utilisateur(session, email="ancien@atlas-sante.test", actif=False)

    reponse = connexion(client, "ancien@atlas-sante.test")

    assert reponse.status_code == 403
    assert "désactivé" in reponse.json()["detail"]


def test_un_email_mal_forme_est_refuse(client):
    assert connexion(client, "pas-un-email").status_code == 422


@pytest.mark.parametrize("code_role", list(CodeRole))
def test_chaque_role_peut_se_connecter(client, session, code_role):
    compte = creer_utilisateur(session, code_role, email=f"{code_role.value}.recette@atlas-sante.test")

    reponse = connexion(client, compte.email)

    assert reponse.status_code == 200
    assert reponse.json()["utilisateur"]["role"] == code_role.value
