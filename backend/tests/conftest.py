"""Configuration commune des tests : base SQLite en mémoire, jamais la base de développement."""

import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ENVIRONNEMENT"] = "test"
os.environ["JWT_CLE_SECRETE"] = "cle-secrete-reservee-aux-tests-automatiques"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.models  # noqa: E402,F401  (enregistre toutes les tables)
from app.core.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def moteur():
    """Base en mémoire neuve, avec toutes les tables, pour un seul test."""
    moteur_de_test = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(moteur_de_test)
    yield moteur_de_test
    moteur_de_test.dispose()


@pytest.fixture
def session(moteur) -> Session:
    """Session pour préparer les données d'un test ; l'API lit la même base."""
    with Session(moteur) as session_de_test:
        yield session_de_test


@pytest.fixture
def client(moteur) -> TestClient:
    """Client HTTP de l'API, branché sur la base du test."""

    def session_de_test():
        with Session(moteur) as session_api:
            yield session_api

    app.dependency_overrides[get_db] = session_de_test
    with TestClient(app) as client_de_test:
        yield client_de_test
    app.dependency_overrides.clear()


@pytest.fixture
def figer_maintenant():
    """Fige l'heure de la clinique vue par l'API, pour tester les règles de délai (RG07, RG08) :

        figer_maintenant(datetime(2026, 12, 7, 8, 0))
    """
    from app.core.horloge import get_horloge

    def figer(moment):
        app.dependency_overrides[get_horloge] = lambda: (lambda: moment)

    yield figer
    app.dependency_overrides.pop(get_horloge, None)
