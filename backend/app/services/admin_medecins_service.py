import secrets

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hacher_mot_de_passe
from app.models import Medecin, Specialite, Utilisateur
from app.repositories.admin_medecin_repository import AdminMedecinRepository
from app.schemas.admin_medecins import MedecinAdmin, MedecinCree, ModificationMedecin, NouveauMedecin


class AdminMedecinsService:
    """Gestion des médecins par l'administrateur (US26, BF22).

    - L'ajout crée le compte du médecin avec un mot de passe provisoire (RG02).
    - Un médecin a toujours au moins une spécialité active (RG03).
    - La désactivation retire le médecin de la recherche ; ses rendez-vous restent en base.
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = AdminMedecinRepository(session)

    def lister(self) -> list[MedecinAdmin]:
        return [MedecinAdmin.depuis(m) for m in self.repository.lister()]

    def creer(self, demande: NouveauMedecin) -> MedecinCree:
        if self.repository.email_pris(demande.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail.")
        specialites = self._specialites(demande.specialite_ids)
        mot_de_passe = secrets.token_urlsafe(9)  # 12 caractères, à changer à la première connexion
        compte = Utilisateur(
            email=demande.email,
            mot_de_passe_hash=hacher_mot_de_passe(mot_de_passe),
            prenom=demande.prenom,
            nom=demande.nom,
            telephone=demande.telephone,
            role=self.repository.role_medecin(),
        )
        medecin = Medecin(
            utilisateur=compte,
            presentation=demande.presentation or None,
            duree_creneau_minutes=demande.duree_creneau_minutes,
            specialites=specialites,
        )
        self.session.add(medecin)
        self.session.commit()
        return MedecinCree(**MedecinAdmin.depuis(medecin).model_dump(), mot_de_passe_provisoire=mot_de_passe)

    def modifier(self, medecin_id: int, demande: ModificationMedecin) -> MedecinAdmin:
        medecin = self.repository.par_id(medecin_id)
        if medecin is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Médecin introuvable.")
        compte = medecin.utilisateur
        champs = demande.model_dump(exclude_unset=True)

        if "email" in champs:
            if self.repository.email_pris(demande.email, sauf_utilisateur_id=compte.id):
                raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail.")
            compte.email = demande.email
        for champ in ("prenom", "nom", "telephone", "actif"):
            if champ in champs and champs[champ] is not None:
                setattr(compte, champ, champs[champ])
        if "presentation" in champs:
            medecin.presentation = demande.presentation or None
        if champs.get("duree_creneau_minutes") is not None:
            medecin.duree_creneau_minutes = demande.duree_creneau_minutes
        if champs.get("specialite_ids") is not None:
            medecin.specialites = self._specialites(demande.specialite_ids)

        self.session.commit()
        return MedecinAdmin.depuis(medecin)

    def _specialites(self, ids: list[int]) -> list[Specialite]:
        specialites = self.repository.specialites_actives(ids)
        if len(specialites) != len(set(ids)):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Spécialité inconnue ou désactivée.")
        return specialites
