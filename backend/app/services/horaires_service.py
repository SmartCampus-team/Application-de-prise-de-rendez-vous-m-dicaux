from fastapi import HTTPException, status

from app.core.dependances import MESSAGE_ACCES_REFUSE
from app.models import CodeRole, Horaire, Medecin, Utilisateur
from app.repositories.horaires_repository import HorairesRepository
from app.schemas.horaires import HorairesMedecin, MedecinGere, MiseAJourHoraires


class HorairesService:
    """Horaires de consultation (US08, BF15).

    La secrétaire gère les horaires de tous les médecins ; un médecin, seulement les siens.
    Remplacer les horaires ne touche à aucun rendez-vous déjà pris.
    """

    def __init__(self, repository: HorairesRepository) -> None:
        self.repository = repository

    def medecins_geres(self, utilisateur: Utilisateur) -> list[MedecinGere]:
        if utilisateur.role.code == CodeRole.SECRETAIRE:
            medecins = self.repository.medecins_actifs()
        else:
            medecins = [utilisateur.medecin] if utilisateur.medecin else []
        return [MedecinGere(id=m.id, nom_affiche=f"Dr {m.utilisateur.prenom} {m.utilisateur.nom}") for m in medecins]

    def lire(self, utilisateur: Utilisateur, medecin_id: int) -> HorairesMedecin:
        return HorairesMedecin.depuis(self._medecin_autorise(utilisateur, medecin_id))

    def remplacer(self, utilisateur: Utilisateur, medecin_id: int, demande: MiseAJourHoraires) -> HorairesMedecin:
        medecin = self._medecin_autorise(utilisateur, medecin_id)
        plages = [
            Horaire(jour_semaine=p.jour_semaine, heure_debut=p.heure_debut, heure_fin=p.heure_fin) for p in demande.plages
        ]
        self.repository.remplacer(medecin, demande.duree_creneau_minutes, plages)
        return HorairesMedecin.depuis(medecin)

    def _medecin_autorise(self, utilisateur: Utilisateur, medecin_id: int) -> Medecin:
        est_le_medecin = utilisateur.medecin is not None and utilisateur.medecin.id == medecin_id
        if utilisateur.role.code != CodeRole.SECRETAIRE and not est_le_medecin:
            raise HTTPException(status.HTTP_403_FORBIDDEN, MESSAGE_ACCES_REFUSE)
        medecin = self.repository.medecin(medecin_id)
        if medecin is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Médecin introuvable.")
        return medecin
