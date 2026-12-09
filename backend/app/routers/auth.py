from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import get_utilisateur_courant
from app.models import Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.schemas.auth import DemandeConnexion, ReponseJeton, UtilisateurConnecte
from app.services.auth_service import AuthService, CompteDesactive, IdentifiantsInvalides

TAG = {"name": "authentification", "description": "Connexion, création de compte et session"}

router = APIRouter(prefix="/auth", tags=[TAG["name"]])

MESSAGE_IDENTIFIANTS = "E-mail ou mot de passe incorrect."


def get_auth_service(session: Session = Depends(get_db)) -> AuthService:
    return AuthService(UtilisateurRepository(session))


@router.post(
    "/login",
    response_model=ReponseJeton,
    summary="Se connecter avec son e-mail et son mot de passe (BF02)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": MESSAGE_IDENTIFIANTS},
        status.HTTP_403_FORBIDDEN: {"description": "Compte désactivé"},
    },
)
def se_connecter(demande: DemandeConnexion, service: AuthService = Depends(get_auth_service)) -> ReponseJeton:
    try:
        return service.connecter(demande.email, demande.mot_de_passe)
    except IdentifiantsInvalides:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, MESSAGE_IDENTIFIANTS) from None
    except CompteDesactive:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Ce compte est désactivé. Contactez le secrétariat de la clinique."
        ) from None


@router.get(
    "/moi",
    response_model=UtilisateurConnecte,
    summary="Lire le compte connecté (vérifie que la session est toujours valide)",
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Jeton absent, invalide ou expiré"}},
)
def lire_compte_connecte(utilisateur: Utilisateur = Depends(get_utilisateur_courant)) -> UtilisateurConnecte:
    return UtilisateurConnecte.depuis(utilisateur)
