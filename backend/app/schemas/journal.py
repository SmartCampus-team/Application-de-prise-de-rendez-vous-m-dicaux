"""Journal d'audit vu par le secrétariat (T11) : dernières actions et historique d'un rendez-vous."""

from datetime import datetime, timedelta

from pydantic import BaseModel

from app.models import ActionAudit, JournalAudit, RendezVous, StatutRendezVous, Utilisateur
from app.schemas.rendez_vous import LIBELLES_STATUT
from app.services.textes import date_et_heure

LIBELLES_ACTION = {
    ActionAudit.CREATION: "Création",
    ActionAudit.MODIFICATION: "Modification",
    ActionAudit.ANNULATION: "Annulation",
}


def nom_complet(utilisateur: Utilisateur) -> str:
    return f"{utilisateur.prenom} {utilisateur.nom}"


def _quand(valeur: dict | None) -> str:
    return date_et_heure(datetime.fromisoformat(valeur["date_heure"])) if valeur else "?"


def resume(entree: JournalAudit) -> str:
    """Une phrase par action : « Déplacé du mardi 8 décembre à 09:00 au jeudi 10 décembre à 10:00 »."""
    if entree.action == ActionAudit.CREATION:
        return f"Réservé pour le {_quand(entree.nouvelle_valeur)}"
    if entree.action == ActionAudit.MODIFICATION:
        return f"Déplacé du {_quand(entree.ancienne_valeur)} au {_quand(entree.nouvelle_valeur)}"
    return f"Annulé (rendez-vous du {_quand(entree.ancienne_valeur or entree.nouvelle_valeur)})"


class EntreeJournal(BaseModel):
    id: int
    action: ActionAudit
    action_libelle: str
    date_heure: datetime
    auteur: str
    auteur_role: str
    resume: str
    ancienne_valeur: dict | None
    nouvelle_valeur: dict | None

    @classmethod
    def depuis(cls, entree: JournalAudit) -> "EntreeJournal":
        return cls(
            id=entree.id,
            action=entree.action,
            action_libelle=LIBELLES_ACTION[entree.action],
            date_heure=entree.date_heure,
            auteur=nom_complet(entree.auteur),
            auteur_role=entree.auteur.role.code.value,
            resume=resume(entree),
            ancienne_valeur=entree.ancienne_valeur,
            nouvelle_valeur=entree.nouvelle_valeur,
        )


class RendezVousResume(BaseModel):
    id: int
    patient: str
    medecin: str
    debut: datetime
    statut: StatutRendezVous
    statut_libelle: str

    @classmethod
    def champs(cls, rendez_vous: RendezVous) -> dict:
        return {
            "id": rendez_vous.id,
            "patient": nom_complet(rendez_vous.patient.utilisateur),
            "medecin": f"Dr {nom_complet(rendez_vous.medecin.utilisateur)}",
            "debut": rendez_vous.date_heure,
            "statut": rendez_vous.statut,
            "statut_libelle": LIBELLES_STATUT[rendez_vous.statut],
        }

    @classmethod
    def depuis(cls, rendez_vous: RendezVous) -> "RendezVousResume":
        return cls(**cls.champs(rendez_vous))


class ActionRecente(EntreeJournal):
    rendez_vous: RendezVousResume

    @classmethod
    def depuis(cls, entree: JournalAudit) -> "ActionRecente":
        return cls(
            **EntreeJournal.depuis(entree).model_dump(), rendez_vous=RendezVousResume.depuis(entree.rendez_vous)
        )


class DetailRendezVous(RendezVousResume):
    medecin_id: int
    modifiable: bool  # à venir et pas encore commencé : le secrétariat peut le déplacer ou l'annuler (US23)
    patient_telephone: str | None
    patient_email: str
    specialites: list[str]
    fin: datetime
    duree_minutes: int
    motif: str
    journal: list[EntreeJournal]

    @classmethod
    def depuis(cls, rendez_vous: RendezVous, maintenant: datetime | None = None) -> "DetailRendezVous":
        patient = rendez_vous.patient.utilisateur
        a_venir = rendez_vous.statut == StatutRendezVous.A_VENIR
        return cls(
            **RendezVousResume.champs(rendez_vous),
            medecin_id=rendez_vous.medecin_id,
            modifiable=a_venir and maintenant is not None and rendez_vous.date_heure > maintenant,
            patient_telephone=patient.telephone,
            patient_email=patient.email,
            specialites=sorted(s.nom for s in rendez_vous.medecin.specialites),
            fin=rendez_vous.date_heure + timedelta(minutes=rendez_vous.duree_minutes),
            duree_minutes=rendez_vous.duree_minutes,
            motif=rendez_vous.motif,
            journal=[EntreeJournal.depuis(e) for e in sorted(rendez_vous.journal, key=lambda e: (e.date_heure, e.id))],
        )
