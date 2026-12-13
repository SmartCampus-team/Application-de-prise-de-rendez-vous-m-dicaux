"""Heure de la clinique, fournie aux routes par une dépendance FastAPI.

Les règles de délai (RG07 : 4 heures, 2 mois ; RG08 : 3 heures) dépendent de l'heure qu'il est. Les tests la
figent avec la fixture `figer_maintenant` (tests/conftest.py), qui remplace cette dépendance.
"""

from collections.abc import Callable
from datetime import datetime

from app.services.creneaux_service import maintenant_clinique


def get_horloge() -> Callable[[], datetime]:
    return maintenant_clinique
