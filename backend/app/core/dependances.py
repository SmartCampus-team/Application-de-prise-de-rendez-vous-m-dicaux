"""Dépendances FastAPI communes : qui est connecté, et a-t-il le droit d'accéder à la route."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import JetonInvalide, decoder_jeton
from app.models import CodeRole, Utilisateur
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


MESSAGE_ACCES_REFUSE = "Vous n'avez pas accès à cette fonctionnalité."


def exiger_role(*roles: CodeRole):
    """Dépendance qui laisse passer seulement les rôles donnés (BNF02).

    Usage : utilisateur: Utilisateur = Depends(exiger_role(CodeRole.ADMIN))
    Sans connexion : 401. Connecté avec un autre rôle : 403.
    """
    autorises = frozenset(roles)

    def verifier_role(utilisateur: Utilisateur = Depends(get_utilisateur_courant)) -> Utilisateur:
        if utilisateur.role.code not in autorises:
            raise HTTPException(status.HTTP_403_FORBIDDEN, MESSAGE_ACCES_REFUSE)
        return utilisateur

    # Lu par tests/test_matrice_roles.py pour vérifier toutes les routes protégées
    verifier_role.roles_autorises = autorises
    return verifier_role
