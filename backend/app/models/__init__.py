"""Modèles SQLAlchemy : une classe par table.

Chaque modèle importé ici est enregistré dans Base.metadata, que lit Alembic pour générer
les migrations. Le schéma complet est décrit dans docs/base-de-donnees/mcd-mld.md.
"""

from app.models.agenda import Horaire, Indisponibilite
from app.models.enums import ActionAudit, CodeRole, MotifIndisponibilite, StatutRendezVous
from app.models.journal_audit import JournalAudit
from app.models.medecin import Medecin, Specialite, medecin_specialite
from app.models.patient import Patient
from app.models.rendez_vous import RendezVous
from app.models.utilisateur import Role, Utilisateur

__all__ = [
    "ActionAudit",
    "CodeRole",
    "Horaire",
    "Indisponibilite",
    "JournalAudit",
    "Medecin",
    "MotifIndisponibilite",
    "Patient",
    "RendezVous",
    "Role",
    "Specialite",
    "StatutRendezVous",
    "Utilisateur",
    "medecin_specialite",
]
