"""Matrice rôles × routes de l'API (US04) : vérifiée automatiquement pour TOUTES les routes protégées.

Chaque route déclarée avec Depends(exiger_role(...)) est appelée avec un compte de chaque rôle :
- sans connexion → 401 ;
- avec un rôle non autorisé → 403.
Une route ajoutée plus tard par un autre ticket est couverte sans modifier ce fichier.
"""

import re

import fastapi.routing
import pytest
from fastapi.routing import APIRoute

from app.main import app
from app.models import CodeRole
from tests.utilitaires import creer_utilisateur, entetes


def roles_exiges(dependant) -> frozenset | None:
    for dependance in dependant.dependencies:
        roles = getattr(dependance.call, "roles_autorises", None)
        if roles is not None:
            return roles
        trouves = roles_exiges(dependance)
        if trouves is not None:
            return trouves
    return None


def routes_api() -> list[tuple[str, APIRoute]]:
    """(chemin complet, route) de toutes les routes de l'API, routers inclus compris."""
    iterer = getattr(fastapi.routing, "iter_route_contexts", None)
    if iterer is None:  # versions de FastAPI où les routes incluses sont déjà à plat dans app.routes
        return [(route.path, route) for route in app.routes if isinstance(route, APIRoute)]
    return [(contexte.path, contexte.route) for contexte in iterer(app.routes) if isinstance(contexte.route, APIRoute)]


def routes_protegees() -> list[tuple[str, str, frozenset]]:
    resultat = []
    for chemin, route in routes_api():
        if (roles := roles_exiges(route.dependant)) is not None:
            chemin_de_test = re.sub(r"\{[^}]+\}", "1", chemin)  # paramètres remplacés par 1
            resultat.extend((methode, chemin_de_test, roles) for methode in sorted(route.methods))
    return resultat


ROUTES = routes_protegees()
CAS_REFUSES = [(m, c, role) for m, c, roles in ROUTES for role in CodeRole if role not in roles]


@pytest.mark.parametrize(("methode", "chemin", "roles"), ROUTES, ids=[f"{m} {c}" for m, c, _ in ROUTES])
def test_route_protegee_sans_connexion_repond_401(client, methode, chemin, roles):
    assert client.request(methode, chemin, json={}).status_code == 401


@pytest.mark.parametrize(
    ("methode", "chemin", "role"), CAS_REFUSES, ids=[f"{m} {c} par {r.value}" for m, c, r in CAS_REFUSES]
)
def test_route_protegee_refusee_aux_autres_roles(client, session, methode, chemin, role):
    compte = creer_utilisateur(session, role)

    assert client.request(methode, chemin, json={}, headers=entetes(compte)).status_code == 403


def test_la_matrice_retrouve_les_routes_de_l_api():
    chemins = {chemin for chemin, _ in routes_api()}

    assert {"/sante", "/auth/login", "/auth/moi"} <= chemins


def test_le_compte_connecte_exige_une_connexion(client):
    assert client.get("/auth/moi").status_code == 401
