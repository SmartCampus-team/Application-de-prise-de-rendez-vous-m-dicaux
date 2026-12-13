"""Sécurité des comptes : hachage des mots de passe (BNF01) et jetons de connexion JWT."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.config import get_settings

ALGORITHME_JWT = "HS256"


class JetonInvalide(Exception):
    """Jeton absent, mal formé, falsifié ou expiré."""


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verifier_mot_de_passe(mot_de_passe: str, empreinte: str) -> bool:
    return bcrypt.checkpw(mot_de_passe.encode("utf-8"), empreinte.encode("utf-8"))


def creer_jeton(utilisateur_id: int, role: str, maintenant: datetime | None = None) -> tuple[str, datetime]:
    """Renvoie le jeton signé et sa date d'expiration (UTC)."""
    configuration = get_settings()
    emission = maintenant or datetime.now(UTC)
    expiration = emission + timedelta(minutes=configuration.jwt_duree_minutes)
    contenu = {"sub": str(utilisateur_id), "role": role, "iat": emission, "exp": expiration}
    return jwt.encode(contenu, configuration.jwt_cle_secrete, algorithm=ALGORITHME_JWT), expiration


def decoder_jeton(jeton: str) -> dict:
    try:
        return jwt.decode(
            jeton,
            get_settings().jwt_cle_secrete,
            algorithms=[ALGORITHME_JWT],
            options={"require": ["sub", "exp"]},
        )
    except jwt.PyJWTError as erreur:
        raise JetonInvalide(str(erreur)) from erreur
