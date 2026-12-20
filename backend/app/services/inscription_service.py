from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hacher_mot_de_passe
from app.models import CodeRole, Patient, Role, Utilisateur
from app.repositories.utilisateur_repository import UtilisateurRepository
from app.schemas.auth import ReponseJeton
from app.schemas.inscription import DemandeInscription
from app.services.auth_service import emettre_jeton
from app.services.patients_service import chiffres_du_telephone


class EmailDejaUtilise(Exception):
    """RG01 : une adresse e-mail ne peut servir qu'à un seul compte."""


class TelephoneDifferent(Exception):
    """Une fiche créée par le secrétariat existe à cette adresse, avec un autre numéro de téléphone (US22)."""


class InscriptionService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.utilisateurs = UtilisateurRepository(session)

    def creer_compte_patient(self, demande: DemandeInscription) -> ReponseJeton:
        existant = self.utilisateurs.par_email(demande.email)
        if existant is not None and not existant.a_un_mot_de_passe and existant.patient is not None:
            return self._activer_la_fiche(existant, demande)
        if existant is not None:
            raise EmailDejaUtilise

        compte = Utilisateur(
            email=demande.email,
            mot_de_passe_hash=hacher_mot_de_passe(demande.mot_de_passe),
            prenom=demande.prenom,
            nom=demande.nom,
            telephone=demande.telephone,
            role=self._role_patient(),
        )
        # BNF04 : date du consentement conservée avec la fiche patient
        self.session.add(Patient(utilisateur=compte, consentement_donnees_le=datetime.now().replace(microsecond=0)))
        try:
            self.session.commit()
        except IntegrityError:  # deux inscriptions simultanées avec la même adresse
            self.session.rollback()
            raise EmailDejaUtilise from None

        return emettre_jeton(compte)  # le patient est connecté dès son inscription

    def _activer_la_fiche(self, compte: Utilisateur, demande: DemandeInscription) -> ReponseJeton:
        """Fiche créée au téléphone par le secrétariat (US22) : le patient la rattache à son compte en ligne s'il
        donne le même numéro que celui donné à la clinique. Ses rendez-vous déjà pris s'y retrouvent."""
        if not compte.telephone or chiffres_du_telephone(compte.telephone) != chiffres_du_telephone(demande.telephone):
            raise TelephoneDifferent
        compte.mot_de_passe_hash = hacher_mot_de_passe(demande.mot_de_passe)
        compte.prenom, compte.nom = demande.prenom, demande.nom
        compte.patient.consentement_donnees_le = datetime.now().replace(microsecond=0)  # BNF04, donné en ligne
        self.session.commit()
        return emettre_jeton(compte)

    def _role_patient(self) -> Role:
        role = self.session.scalar(select(Role).where(Role.code == CodeRole.PATIENT))
        return role or Role(code=CodeRole.PATIENT, libelle="Patient")
