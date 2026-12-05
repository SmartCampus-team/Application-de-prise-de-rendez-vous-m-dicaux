"""Point d'entrée de l'API : uvicorn app.main:app --reload"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, settings
from app.routers import sante

DESCRIPTION = """
API REST du site **Atlas Santé** : prise de rendez-vous médicaux en ligne pour la Clinique Atlas.

Architecture en couches (BNF12) : `routers` → `services` → `repositories` → `models`.
"""


def creer_application(configuration: Settings = settings) -> FastAPI:
    application = FastAPI(
        title=configuration.nom_application,
        version=configuration.version,
        description=DESCRIPTION,
        openapi_tags=[{"name": "santé", "description": "État de l'API et de la base de données"}],
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=configuration.liste_cors_origines,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    application.include_router(sante.router)
    return application


app = creer_application()
