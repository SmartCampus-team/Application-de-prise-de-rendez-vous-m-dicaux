"""Accès aux données d'un patient (BNF02) : chacun ne voit que ce qui le concerne."""

from fastapi import HTTPException, status

from app.core.dependances import MESSAGE_ACCES_REFUSE
from app.models import CodeRole, Utilisateur


def peut_consulter_patient(utilisateur: Utilisateur, patient_id: int) -> bool:
    """Un patient ne lit que son propre dossier ; le secrétariat lit tous les dossiers (BF19 à BF21).

    Le médecin accède aux rendez-vous de ses patients par son agenda (BNF05), pas par cette règle ;
    l'administrateur n'accède jamais aux données de santé.
    """
    if utilisateur.role.code == CodeRole.SECRETAIRE:
        return True
    if utilisateur.role.code == CodeRole.PATIENT:
        return utilisateur.patient is not None and utilisateur.patient.id == patient_id
    return False


def exiger_acces_patient(utilisateur: Utilisateur, patient_id: int) -> None:
    if not peut_consulter_patient(utilisateur, patient_id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, MESSAGE_ACCES_REFUSE)
