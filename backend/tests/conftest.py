"""Configuration commune des tests : base SQLite en mémoire, jamais la base de développement."""

import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ENVIRONNEMENT"] = "test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as client_de_test:
        yield client_de_test
