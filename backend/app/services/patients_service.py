"""Recherche d'un patient par nom, téléphone ou adresse e-mail, et sa fiche (US24, BF16).

Le secrétariat retrouve un patient qui appelle : par son nom (sans tenir compte des accents ni de l'ordre
prénom/nom), par son numéro (« 06 00 00 00 01 », « +212 6 00 00 00 01 ») ou par son adresse e-mail.
"""

import re
from collections.abc import Callable
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Patient, StatutRendezVous
from app.repositories.patient_repository import PatientRepository
from app.schemas.patients import FichePatient, PatientTrouve, RendezVousDuPatient
from app.services.cloture_service import clore_les_rendez_vous_passes
from app.services.creneaux_service import maintenant_clinique
from app.services.medecin_service import normaliser

NOMBRE_MAXIMAL_DE_RESULTATS = 20


def chiffres_du_telephone(texte: str) -> str:
    """« +212 6 00-00 00 01 » → « 0600000001 » : chiffres seuls, indicatif du Maroc remplacé par le 0."""
    chiffres = re.sub(r"\D", "", texte)
    return "0" + chiffres[3:] if chiffres.startswith("212") else chiffres


def correspond(patient: Patient, recherche: str) -> bool:
    compte = patient.utilisateur
    if any(c.isdigit() for c in recherche):
        return bool(compte.telephone) and chiffres_du_telephone(recherche) in chiffres_du_telephone(compte.telephone)
    texte = normaliser(f"{compte.prenom} {compte.nom} {compte.prenom} {compte.email}")
    return all(mot in texte for mot in normaliser(recherche).split())


class PatientsService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.repository = PatientRepository(session)
        self.horloge = horloge

    def rechercher(self, recherche: str) -> list[PatientTrouve]:
        trouves = [p for p in self.repository.tous() if correspond(p, recherche)]
        trouves.sort(key=lambda p: (normaliser(p.utilisateur.nom), normaliser(p.utilisateur.prenom)))
        trouves = trouves[:NOMBRE_MAXIMAL_DE_RESULTATS]
        prochains = self.repository.prochains_rendez_vous([p.id for p in trouves], self.horloge())
        return [PatientTrouve.depuis(p, prochains.get(p.id)) for p in trouves]

    def fiche(self, patient_id: int) -> FichePatient:
        patient = self.repository.par_id(patient_id)
        if patient is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient introuvable.")
        maintenant = self.horloge()
        clore_les_rendez_vous_passes(self.session, maintenant)  # RG11 : statuts à jour
        rendez_vous = [RendezVousDuPatient.depuis(r) for r in self.repository.rendez_vous(patient.id)]
        a_venir = [r for r in rendez_vous if r.statut == StatutRendezVous.A_VENIR]
        historique = [r for r in reversed(rendez_vous) if r.statut != StatutRendezVous.A_VENIR]
        return FichePatient(
            **PatientTrouve.depuis(patient, a_venir[0].debut if a_venir else None).model_dump(),
            inscrit_le=patient.utilisateur.cree_le,
            a_venir=a_venir,
            historique=historique,
        )
