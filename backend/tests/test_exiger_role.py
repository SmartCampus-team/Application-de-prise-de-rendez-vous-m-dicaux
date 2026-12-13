"""Dépendance exiger_role (US04, BNF02) : 401 sans connexion, 403 si le rôle n'a pas le droit."""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import exiger_role
from app.models import CodeRole, Utilisateur
from tests.utilitaires import creer_utilisateur, entetes


@pytest.fixture
def client_mini(moteur):
    """Petite application avec deux routes protégées, pour tester la dépendance seule."""
    mini = FastAPI()

    @mini.get("/reserve-admin")
    def reserve_admin(utilisateur: Utilisateur = Depends(exiger_role(CodeRole.ADMIN))):
        return {"id": utilisateur.id}

    @mini.get("/reserve-personnel-soignant")
    def reserve_personnel(utilisateur: Utilisateur = Depends(exiger_role(CodeRole.MEDECIN, CodeRole.SECRETAIRE))):
        return {"id": utilisateur.id}

    def session_de_test():
        with Session(moteur) as session_api:
            yield session_api

    mini.dependency_overrides[get_db] = session_de_test
    return TestClient(mini)


def test_sans_connexion_la_reponse_est_401(client_mini):
    assert client_mini.get("/reserve-admin").status_code == 401


def test_un_role_non_autorise_recoit_403(client_mini, session):
    patient = creer_utilisateur(session, CodeRole.PATIENT)

    reponse = client_mini.get("/reserve-admin", headers=entetes(patient))

    assert reponse.status_code == 403
    assert reponse.json() == {"detail": "Vous n'avez pas accès à cette fonctionnalité."}


def test_le_role_autorise_passe_et_recoit_l_utilisateur(client_mini, session):
    admin = creer_utilisateur(session, CodeRole.ADMIN)

    reponse = client_mini.get("/reserve-admin", headers=entetes(admin))

    assert reponse.status_code == 200
    assert reponse.json() == {"id": admin.id}


@pytest.mark.parametrize(
    ("code_role", "statut"),
    [(CodeRole.MEDECIN, 200), (CodeRole.SECRETAIRE, 200), (CodeRole.PATIENT, 403), (CodeRole.ADMIN, 403)],
)
def test_plusieurs_roles_autorises(client_mini, session, code_role, statut):
    compte = creer_utilisateur(session, code_role)

    assert client_mini.get("/reserve-personnel-soignant", headers=entetes(compte)).status_code == statut


def test_la_dependance_expose_ses_roles_pour_la_matrice():
    assert exiger_role(CodeRole.ADMIN).roles_autorises == frozenset({CodeRole.ADMIN})
