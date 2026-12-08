"""Valeurs fermées utilisées par les modèles."""

from enum import StrEnum


class CodeRole(StrEnum):
    PATIENT = "patient"
    MEDECIN = "medecin"
    SECRETAIRE = "secretaire"
    ADMIN = "admin"


class StatutRendezVous(StrEnum):
    A_VENIR = "a_venir"
    TERMINE = "termine"
    ANNULE = "annule"
    ABSENT = "absent"


class MotifIndisponibilite(StrEnum):
    CONGES = "conges"
    REUNION = "reunion"
    FORMATION = "formation"
    GARDE = "garde"


class ActionAudit(StrEnum):
    CREATION = "creation"
    MODIFICATION = "modification"
    ANNULATION = "annulation"
