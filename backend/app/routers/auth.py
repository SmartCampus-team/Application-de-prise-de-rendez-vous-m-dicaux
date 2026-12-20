from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependances import get_utilisateur_courant
from app.models import Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.schemas.auth import DemandeConnexion, ReponseJeton, UtilisateurConnecte
from app.schemas.inscription import DemandeInscription
from app.services.auth_service import AuthService, CompteDesactive, IdentifiantsInvalides
from app.services.inscription_service import EmailDejaUtilise, InscriptionService, TelephoneDifferent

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


@router.post(
    "/register",
    response_model=ReponseJeton,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte patient (BF01) ; le patient est connecté dans la foulée",
    responses={
        status.HTTP_409_CONFLICT: {
            "description": "Adresse e-mail déjà utilisée (RG01), ou fiche du secrétariat avec un autre téléphone"
        }
    },
)
def creer_compte(demande: DemandeInscription, session: Session = Depends(get_db)) -> ReponseJeton:
    try:
        return InscriptionService(session).creer_compte_patient(demande)
    except EmailDejaUtilise:
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail.") from None
    except TelephoneDifferent:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "La clinique a déjà une fiche à cette adresse e-mail. Saisissez le numéro de téléphone donné au "
            "secrétariat pour la retrouver, ou appelez la clinique.",
        ) from None
