"""Dépendances FastAPI communes : qui est connecté, et a-t-il le droit d'accéder à la route."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import JetonInvalide, decoder_jeton
from app.models import Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository

schema_jeton = HTTPBearer(auto_error=False, description="Jeton obtenu par POST /auth/login")


def _non_authentifie(message: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, message, headers={"WWW-Authenticate": "Bearer"})


def get_utilisateur_courant(
    identifiants: HTTPAuthorizationCredentials | None = Depends(schema_jeton),
    session: Session = Depends(get_db),
) -> Utilisateur:
    """Lit le jeton de l'en-tête Authorization et renvoie le compte connecté, ou répond 401."""
    if identifiants is None:
        raise _non_authentifie("Connexion requise.")
    try:
        contenu = decoder_jeton(identifiants.credentials)
        utilisateur_id = int(contenu["sub"])
    except (JetonInvalide, ValueError):
        raise _non_authentifie("Session expirée ou invalide. Reconnectez-vous.") from None
    utilisateur = UtilisateurRepository(session).par_id(utilisateur_id)
    if utilisateur is None or not utilisateur.actif:
        raise _non_authentifie("Session expirée ou invalide. Reconnectez-vous.")
    return utilisateur
