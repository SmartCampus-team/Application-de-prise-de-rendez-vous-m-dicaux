"""Configuration commune des tests : base SQLite en mémoire, jamais la base de développement."""

import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ENVIRONNEMENT"] = "test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.models  # noqa: E402,F401  (enregistre toutes les tables)
from app.core.database import Base  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as client_de_test:
        yield client_de_test


@pytest.fixture
def session() -> Session:
    """Session sur une base en mémoire neuve, avec toutes les tables, pour un seul test."""
    moteur = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(moteur)
    with Session(moteur) as session_de_test:
        yield session_de_test
    moteur.dispose()
