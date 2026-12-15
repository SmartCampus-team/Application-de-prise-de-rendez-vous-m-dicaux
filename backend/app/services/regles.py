"""Règles de gestion des rendez-vous partagées par plusieurs écrans et services."""

from datetime import datetime, timedelta

from app.models import RendezVous, StatutRendezVous

DELAI_MODIFICATION = timedelta(hours=3)  # RG08


def modifiable_en_ligne(rendez_vous: RendezVous, maintenant: datetime) -> bool:
    """RG08 : le patient modifie ou annule en ligne tant qu'il reste plus de 3 heures avant le rendez-vous."""
    return rendez_vous.statut == StatutRendezVous.A_VENIR and rendez_vous.date_heure - maintenant > DELAI_MODIFICATION
