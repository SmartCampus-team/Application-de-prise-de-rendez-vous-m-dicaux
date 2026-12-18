"""Réservation d'un créneau libre par le patient (US10, BF07).

Contrôles, dans cet ordre :
- RG07 : ni créneau passé, ni à moins de 4 heures, ni au-delà de 2 mois (mêmes bornes que les créneaux affichés) ;
- le début correspond à un créneau des horaires du médecin, découpés selon sa durée (RG04) ;
- RG06 : le patient n'a pas déjà un rendez-vous à ce moment-là, ni un rendez-vous à venir chez ce médecin ;
- RG05 : le créneau est encore libre.
Le rendez-vous est créé « À venir », avec son auteur (cree_par) et sa date de création (cree_le), et la
création est écrite dans le journal d'audit, dans la même transaction (T11, BNF13).

Double réservation simultanée (US11, BNF06) : si deux patients passent les contrôles au même instant, la
contrainte UNIQUE (medecin_id, date_heure, actif) de la base n'enregistre que le premier. L'erreur
d'intégrité du second annule sa transaction et devient une réponse 409.
"""

from collections.abc import Callable
from datetime import datetime, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import ActionAudit, Medecin, Patient, RendezVous, StatutRendezVous, Utilisateur
from app.repositories.disponibilites_repository import DisponibilitesRepository
from app.repositories.rendez_vous_repository import RendezVousRepository
from app.schemas.rendez_vous import DemandeReservation
from app.services.creneaux_service import CreneauxService, maintenant_clinique
from app.services.journal_service import JournalService
from app.services.textes import date_et_heure, date_longue

MESSAGE_CRENEAU_PRIS = "Ce créneau vient d'être réservé. Choisissez-en un autre."


class ReservationRefusee(Exception):
    """Réservation impossible : `statut` est le code HTTP à renvoyer, `message` la raison affichée au patient."""

    def __init__(self, statut: int, message: str) -> None:
        super().__init__(message)
        self.statut = statut
        self.message = message


def nom_du_medecin(medecin: Medecin) -> str:
    return f"Dr {medecin.utilisateur.prenom} {medecin.utilisateur.nom}"


class ReservationService:
    def __init__(self, session: Session, horloge: Callable[[], datetime] = maintenant_clinique) -> None:
        self.session = session
        self.creneaux = CreneauxService(DisponibilitesRepository(session), horloge)
        self.rendez_vous = RendezVousRepository(session)
        self.journal = JournalService(session, horloge)

    def reserver(self, auteur: Utilisateur, demande: DemandeReservation) -> RendezVous:
        medecin = self.creneaux.repository.medecin_actif(demande.medecin_id)
        if medecin is None:
            raise ReservationRefusee(404, "Médecin introuvable.")
        self.verifier_creneau(medecin, demande.debut, auteur.patient)
        rendez_vous = RendezVous(
            patient_id=auteur.patient.id,
            medecin_id=medecin.id,
            date_heure=demande.debut,
            duree_minutes=medecin.duree_creneau_minutes,
            motif=demande.motif,
            statut=StatutRendezVous.A_VENIR,
            cree_par_id=auteur.id,
        )
        self.session.add(rendez_vous)
        self.journal.enregistrer(ActionAudit.CREATION, rendez_vous, auteur)
        self.enregistrer()
        return rendez_vous

    def enregistrer(self) -> None:
        """Valide la transaction ; si la base refuse le créneau (pris entre-temps), rien n'est enregistré."""
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ReservationRefusee(409, MESSAGE_CRENEAU_PRIS) from None

    def verifier_creneau(
        self, medecin: Medecin, debut: datetime, patient: Patient, ignorer: RendezVous | None = None
    ) -> None:
        """Lève ReservationRefusee si le patient ne peut pas prendre ce créneau chez ce médecin.

        `ignorer` : le rendez-vous que le patient déplace (US16) ; il ne compte ni comme occupé ni pour RG06.
        """
        maintenant = self.creneaux.horloge()
        premier, dernier = self.creneaux.bornes()
        if debut <= maintenant:
            raise ReservationRefusee(422, "Ce créneau est déjà passé. Choisissez-en un autre.")
        if debut < premier:
            raise ReservationRefusee(
                422,
                "La réservation en ligne se fait au moins 4 heures à l'avance (RG07). "
                "Pour un rendez-vous plus proche, appelez le secrétariat de la clinique.",
            )
        if debut > dernier:
            raise ReservationRefusee(
                422, f"La réservation en ligne est ouverte 2 mois à l'avance, jusqu'au {date_longue(dernier)} (RG07)."
            )
        if debut not in {c.debut for c in self.creneaux.creneaux_prevus(medecin, debut.date())}:
            raise ReservationRefusee(
                422, f"Ce créneau ne correspond pas aux horaires de consultation de {nom_du_medecin(medecin)}."
            )
        self.verifier_rg06(medecin, debut, patient, maintenant, ignorer)
        ignorer_id = ignorer.id if ignorer else None
        if debut not in {c.debut for c in self.creneaux.creneaux_du_jour(medecin, debut.date(), ignorer_id)}:
            raise ReservationRefusee(409, MESSAGE_CRENEAU_PRIS)

    def verifier_rg06(
        self, medecin: Medecin, debut: datetime, patient: Patient, maintenant: datetime, ignorer: RendezVous | None
    ) -> None:
        fin = debut + timedelta(minutes=medecin.duree_creneau_minutes)
        a_venir = [r for r in self.rendez_vous.a_venir_du_patient(patient.id, maintenant) if r is not ignorer]
        for autre in a_venir:
            fin_autre = autre.date_heure + timedelta(minutes=autre.duree_minutes)
            if autre.date_heure < fin and fin_autre > debut:
                raise ReservationRefusee(
                    409,
                    f"Vous avez déjà un rendez-vous à ce moment-là : {nom_du_medecin(autre.medecin)}, "
                    f"le {date_et_heure(autre.date_heure)} (RG06).",
                )
        for autre in a_venir:
            if autre.medecin_id == medecin.id:
                raise ReservationRefusee(
                    409,
                    f"Vous avez déjà un rendez-vous à venir avec {nom_du_medecin(medecin)}, le "
                    f"{date_et_heure(autre.date_heure)}. Modifiez-le ou annulez-le avant d'en réserver un autre (RG06).",
                )
