"""Point d'entrée de l'API : uvicorn app.main:app --reload"""

import importlib
import pkgutil
from types import ModuleType

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import routers
from app.core.config import Settings, settings
from app.core.securite import EntetesDeSecurite

DESCRIPTION = """
API REST du site **Atlas Santé** : prise de rendez-vous médicaux en ligne pour la Clinique Atlas.

Architecture en couches (BNF12) : `routers` → `services` → `repositories` → `models`.

Routes protégées : obtenir un jeton par `POST /auth/login`, puis cliquer sur **Authorize** et le coller.
"""


def modules_de_routes() -> list[ModuleType]:
    """Tous les modules de app/routers qui définissent un `router`.

    Une nouvelle fonctionnalité ajoute son fichier dans app/routers, sans modifier ce fichier :
    plusieurs branches peuvent ainsi ajouter des routes en parallèle sans conflit Git.
    """
    modules = [importlib.import_module(f"{routers.__name__}.{info.name}") for info in pkgutil.iter_modules(routers.__path__)]
    return sorted((m for m in modules if hasattr(m, "router")), key=lambda m: m.__name__)


def creer_application(configuration: Settings = settings) -> FastAPI:
    modules = modules_de_routes()
    application = FastAPI(
        title=configuration.nom_application,
        version=configuration.version,
        description=DESCRIPTION,
        openapi_tags=[m.TAG for m in modules if hasattr(m, "TAG")],
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=configuration.liste_cors_origines,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    # Ajouté après CORS, donc appliqué à toutes les réponses, y compris les réponses CORS (T10)
    application.add_middleware(EntetesDeSecurite, https=configuration.environnement == "demo")
    for module in modules:
        application.include_router(module.router)
    return application


app = creer_application()
