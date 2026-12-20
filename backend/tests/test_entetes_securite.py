"""T10 · En-têtes de sécurité et CORS limité au site (BNF03)."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from tests.utilitaires import creer_utilisateur, entetes

SITE = "http://localhost:5173"


def test_en_tetes_de_securite_sur_une_reponse_publique(client):
    reponse = client.get("/sante")
    assert reponse.headers["x-content-type-options"] == "nosniff"
    assert reponse.headers["x-frame-options"] == "DENY"
    assert reponse.headers["referrer-policy"] == "no-referrer"
    assert reponse.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"
    assert "cache-control" not in reponse.headers
    assert "strict-transport-security" not in reponse.headers  # HSTS seulement en démonstration (HTTPS)


def test_en_tetes_aussi_sur_les_erreurs(client):
    reponse = client.get("/auth/moi")
    assert reponse.status_code == 401
    assert reponse.headers["x-content-type-options"] == "nosniff"


def test_reponse_connectee_jamais_mise_en_cache(client, session):
    patient = creer_utilisateur(session)
    reponse = client.get("/auth/moi", headers=entetes(patient))
    assert reponse.status_code == 200
    assert reponse.headers["cache-control"] == "no-store"


def test_la_documentation_reste_utilisable(client):
    reponse = client.get("/docs")
    assert reponse.status_code == 200
    assert "content-security-policy" not in reponse.headers


def test_cors_accepte_le_site(client):
    reponse = client.options(
        "/auth/login", headers={"Origin": SITE, "Access-Control-Request-Method": "POST"}
    )
    assert reponse.headers["access-control-allow-origin"] == SITE


def test_cors_refuse_un_autre_site(client):
    reponse = client.options(
        "/auth/login", headers={"Origin": "https://site-pirate.example", "Access-Control-Request-Method": "POST"}
    )
    assert "access-control-allow-origin" not in reponse.headers
    assert client.get("/sante", headers={"Origin": "https://site-pirate.example"}).headers.get(
        "access-control-allow-origin"
    ) is None


@pytest.mark.parametrize("origines", ["*", "https://*.atlas-sante.ma", "localhost:5173", "http://localhost:5173/"])
def test_configuration_cors_trop_large_refusee(origines):
    with pytest.raises(ValidationError, match="CORS_ORIGINES"):
        Settings(cors_origines=origines)


def test_configuration_cors_de_demonstration_acceptee():
    reglages = Settings(cors_origines="http://localhost:5173, https://demo.atlas-sante.ma")
    assert reglages.liste_cors_origines == ["http://localhost:5173", "https://demo.atlas-sante.ma"]


def test_hsts_en_demonstration_seulement():
    from fastapi.testclient import TestClient

    from app.main import creer_application

    demonstration = creer_application(Settings(environnement="demo", jwt_cle_secrete="x" * 48))
    with TestClient(demonstration) as client_demo:
        assert client_demo.get("/sante").headers["strict-transport-security"].startswith("max-age=31536000")


@pytest.mark.parametrize("cle", [None, "trop-courte"])
def test_t13_la_demonstration_exige_une_cle_jwt_propre(monkeypatch, cle):
    monkeypatch.delenv("JWT_CLE_SECRETE")  # None : la clé de développement écrite dans le dépôt
    reglages = {"environnement": "demo"} | ({"jwt_cle_secrete": cle} if cle else {})
    with pytest.raises(ValidationError, match="JWT_CLE_SECRETE"):
        Settings(**reglages)
    Settings(environnement="local")  # en local, la clé de développement reste acceptée
