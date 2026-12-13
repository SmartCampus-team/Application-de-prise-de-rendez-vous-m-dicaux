"""Dates écrites en toutes lettres dans les messages de l'API, sans dépendre de la langue du serveur."""

from datetime import date, datetime

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def date_longue(jour: date) -> str:
    """« mardi 8 décembre »"""
    return f"{JOURS[jour.weekday()]} {jour.day} {MOIS[jour.month - 1]}"


def date_et_heure(moment: datetime) -> str:
    """« mardi 8 décembre à 09:00 »"""
    return f"{date_longue(moment)} à {moment:%H:%M}"
