from app.core.security import creer_jeton, hacher_mot_de_passe, verifier_mot_de_passe
from app.models import Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.schemas.auth import ReponseJeton, UtilisateurConnecte

# Empreinte de référence : on vérifie toujours un mot de passe, même pour une adresse inconnue,
# pour que le temps de réponse ne révèle pas si un compte existe.
_EMPREINTE_FICTIVE = hacher_mot_de_passe("mot-de-passe-fictif")


class IdentifiantsInvalides(Exception):
    """E-mail inconnu ou mot de passe faux : le message ne dit jamais lequel des deux."""


class CompteDesactive(Exception):
    """Le compte existe et le mot de passe est bon, mais l'administrateur l'a désactivé."""


class AuthService:
    def __init__(self, repository: UtilisateurRepository) -> None:
        self.repository = repository

    def connecter(self, email: str, mot_de_passe: str) -> ReponseJeton:
        utilisateur = self.repository.par_email(email)
        # Même calcul bcrypt avec ou sans compte : la durée de la réponse ne révèle pas si l'adresse existe
        avec_mot_de_passe = utilisateur is not None and utilisateur.a_un_mot_de_passe
        empreinte = utilisateur.mot_de_passe_hash if avec_mot_de_passe else _EMPREINTE_FICTIVE
        mot_de_passe_ok = verifier_mot_de_passe(mot_de_passe, empreinte)
        if not avec_mot_de_passe or not mot_de_passe_ok:
            raise IdentifiantsInvalides
        if not utilisateur.actif:
            raise CompteDesactive
        return emettre_jeton(utilisateur)


def emettre_jeton(utilisateur: Utilisateur) -> ReponseJeton:
    jeton, expiration = creer_jeton(utilisateur.id, utilisateur.role.code.value)
    return ReponseJeton(access_token=jeton, expire_le=expiration, utilisateur=UtilisateurConnecte.depuis(utilisateur))
