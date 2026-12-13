import re
import unicodedata

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Specialite
from app.repositories.admin_specialite_repository import AdminSpecialiteRepository
from app.schemas.admin_specialites import ModificationSpecialite, NouvelleSpecialite, SpecialiteAdmin


def creer_slug(nom: str) -> str:
    """« Médecine générale » → « medecine-generale » (utilisé dans l'adresse : ?specialite=…)."""
    sans_accents = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sans_accents.lower()).strip("-") or "specialite"


class AdminSpecialitesService:
    """Gestion des spécialités par l'administrateur (US25, BF23).

    Une spécialité rattachée à un médecin ne se supprime pas : elle se désactive, et disparaît
    alors des tuiles et des filtres côté patient.
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = AdminSpecialiteRepository(session)

    def lister(self) -> list[SpecialiteAdmin]:
        return [self._vers_schema(s, n) for s, n in self.repository.lister_avec_nombre_de_medecins()]

    def creer(self, demande: NouvelleSpecialite) -> SpecialiteAdmin:
        if self.repository.nom_pris(demande.nom):
            raise HTTPException(status.HTTP_409_CONFLICT, "Cette spécialité existe déjà.")
        specialite = Specialite(nom=demande.nom, slug=self._slug_libre(creer_slug(demande.nom)), active=True)
        self.session.add(specialite)
        self.session.commit()
        return self._vers_schema(specialite, 0)

    def modifier(self, specialite_id: int, demande: ModificationSpecialite) -> SpecialiteAdmin:
        specialite = self._ou_404(specialite_id)
        if demande.nom is not None:
            if self.repository.nom_pris(demande.nom, sauf_id=specialite.id):
                raise HTTPException(status.HTTP_409_CONFLICT, "Cette spécialité existe déjà.")
            specialite.nom = demande.nom  # le slug ne change pas : les liens déjà partagés restent valables
        if demande.active is not None:
            specialite.active = demande.active
        self.session.commit()
        return self._vers_schema(specialite, self.repository.nombre_de_medecins(specialite.id))

    def supprimer(self, specialite_id: int) -> None:
        specialite = self._ou_404(specialite_id)
        if self.repository.nombre_de_medecins(specialite.id) > 0:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "Cette spécialité est rattachée à au moins un médecin : désactivez-la au lieu de la supprimer.",
            )
        self.session.delete(specialite)
        self.session.commit()

    def _ou_404(self, specialite_id: int) -> Specialite:
        specialite = self.repository.par_id(specialite_id)
        if specialite is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Spécialité introuvable.")
        return specialite

    def _slug_libre(self, slug: str) -> str:
        candidat, numero = slug, 2
        while self.repository.slug_pris(candidat):
            candidat, numero = f"{slug}-{numero}", numero + 1
        return candidat

    @staticmethod
    def _vers_schema(specialite: Specialite, nb_medecins: int) -> SpecialiteAdmin:
        return SpecialiteAdmin(
            id=specialite.id, nom=specialite.nom, slug=specialite.slug, active=specialite.active, nb_medecins=nb_medecins
        )
