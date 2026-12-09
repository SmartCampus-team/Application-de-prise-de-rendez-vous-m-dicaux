"""Types de champs partagés par plusieurs schémas."""

import re
from typing import Annotated

from pydantic import AfterValidator

_FORME_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def _valider_email(valeur: str) -> str:
    valeur = valeur.strip().lower()
    if len(valeur) > 255 or not _FORME_EMAIL.match(valeur):
        raise ValueError("Adresse e-mail invalide.")
    return valeur


# Adresse e-mail mise en minuscules ; les domaines de test (.test) sont acceptés pour les données fictives.
AdresseEmail = Annotated[str, AfterValidator(_valider_email)]
