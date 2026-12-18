"""Types de champs partagés par plusieurs schémas."""

import re
from typing import Annotated

from pydantic import AfterValidator

_FORME_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_TELEPHONE_MAROC = re.compile(r"^0[5-7]\d{8}$")


def _valider_email(valeur: str) -> str:
    valeur = valeur.strip().lower()
    if len(valeur) > 255 or not _FORME_EMAIL.match(valeur):
        raise ValueError("Adresse e-mail invalide.")
    return valeur


# Adresse e-mail mise en minuscules ; les domaines de test (.test) sont acceptés pour les données fictives.
AdresseEmail = Annotated[str, AfterValidator(_valider_email)]


def _valider_telephone(valeur: str) -> str:
    chiffres = re.sub(r"[\s.\-]", "", valeur)
    if chiffres.startswith("+212"):
        chiffres = "0" + chiffres[4:]
    elif chiffres.startswith("00212"):
        chiffres = "0" + chiffres[5:]
    if not _TELEPHONE_MAROC.match(chiffres):
        raise ValueError("Numéro de téléphone invalide (exemple : 06 12 34 56 78).")
    return chiffres


# Numéro marocain (fixe 05, mobile 06 ou 07), enregistré sous la forme 0612345678.
Telephone = Annotated[str, AfterValidator(_valider_telephone)]

# Lettres de toutes les langues, séparées par une espace, une apostrophe ou un tiret (« El Amrani », « Aït-Ouarrime »).
_NOM_PERSONNE = re.compile(r"^[^\W\d_]+(?:[ '’-][^\W\d_]+)*$")


def _valider_nom(valeur: str) -> str:
    valeur = " ".join(valeur.split())
    if not 1 <= len(valeur) <= 100 or not _NOM_PERSONNE.match(valeur):
        raise ValueError("Lettres, espaces, apostrophes et tirets uniquement.")
    return valeur


# T10 (BNF03) : un nom ne contient ni chiffre ni signe comme < > " ; ou =, refusés dès l'entrée dans l'API.
NomPersonne = Annotated[str, AfterValidator(_valider_nom)]
