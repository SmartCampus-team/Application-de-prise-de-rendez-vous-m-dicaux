from app.core.config import settings
from app.repositories.sante_repository import SanteRepository
from app.services.sante_service import SanteService


def test_sante_repond_ok_quand_la_base_repond(client):
    reponse = client.get("/sante")

    assert reponse.status_code == 200
    assert reponse.json() == {
        "statut": "ok",
        "version": settings.version,
        "environnement": "test",
        "base_de_donnees": "ok",
    }


def test_sante_signale_une_base_indisponible():
    class RepositoryEnPanne(SanteRepository):
        def __init__(self):
            pass

        def base_disponible(self) -> bool:
            return False

    etat = SanteService(RepositoryEnPanne(), settings).etat()

    assert etat.statut == "degrade"
    assert etat.base_de_donnees == "indisponible"


def test_documentation_openapi_accessible(client):
    assert client.get("/docs").status_code == 200
    schema = client.get("/openapi.json").json()
    assert schema["info"]["title"] == "Atlas Santé API"
    assert "/sante" in schema["paths"]


def test_cors_autorise_le_site_en_local(client):
    reponse = client.options(
        "/sante",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )

    assert reponse.status_code == 200
    assert reponse.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_refuse_un_site_inconnu(client):
    reponse = client.options(
        "/sante",
        headers={"Origin": "https://site-inconnu.example", "Access-Control-Request-Method": "GET"},
    )

    assert "access-control-allow-origin" not in reponse.headers
