import secrets

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hacher_mot_de_passe
from app.models import CodeRole, Utilisateur
from app.repositories.admin_compte_repository import AdminCompteRepository
from app.schemas.admin_comptes import CompteAdmin, CompteCree, ModificationCompte, MotDePasseProvisoire, NouveauCompte
from app.services.medecin_service import normaliser

ORDRE_DES_ROLES = [CodeRole.ADMIN, CodeRole.SECRETAIRE, CodeRole.MEDECIN, CodeRole.PATIENT]
LIMITE_DE_LA_LISTE = 200


def mot_de_passe_provisoire() -> str:
    return secrets.token_urlsafe(9)  # 12 caractères, comme pour les médecins (US26)


class AdminComptesService:
    """Gestion des comptes par l'administrateur (US27, BF23).

    - Création des comptes du personnel (secrétaire, administrateur) avec un mot de passe provisoire (RG02).
    - Passage de secrétaire à administrateur et inversement ; un patient ou un médecin garde son rôle.
    - Désactivation de n'importe quel compte : il ne peut plus se connecter, ses rendez-vous restent en base.
    - La clinique garde toujours un administrateur actif, et personne ne se désactive ni ne se rétrograde soi-même.
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = AdminCompteRepository(session)

    def lister(self, role: CodeRole | None = None, recherche: str | None = None) -> list[CompteAdmin]:
        comptes = self.repository.lister(role)
        if recherche:
            cherche = normaliser(recherche)
            comptes = [c for c in comptes if cherche in normaliser(f"{c.prenom} {c.nom} {c.nom} {c.email}")]
        comptes.sort(key=lambda c: ORDRE_DES_ROLES.index(c.role.code))  # tri stable : nom, prénom dans chaque rôle
        return [CompteAdmin.depuis(c) for c in comptes[:LIMITE_DE_LA_LISTE]]

    def creer(self, demande: NouveauCompte) -> CompteCree:
        if self.repository.email_pris(demande.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail.")
        mot_de_passe = mot_de_passe_provisoire()
        compte = Utilisateur(
            email=demande.email,
            mot_de_passe_hash=hacher_mot_de_passe(mot_de_passe),
            prenom=demande.prenom,
            nom=demande.nom,
            telephone=demande.telephone,
            role=self.repository.role(CodeRole(demande.role)),
        )
        self.session.add(compte)
        self.session.commit()
        return CompteCree(**CompteAdmin.depuis(compte).model_dump(), mot_de_passe_provisoire=mot_de_passe)

    def modifier(self, compte_id: int, demande: ModificationCompte, administrateur: Utilisateur) -> CompteAdmin:
        compte = self._compte(compte_id)
        nouveau_role = CodeRole(demande.role) if demande.role is not None else compte.role.code
        desactive = demande.actif is False

        if nouveau_role != compte.role.code and compte.role.code not in (CodeRole.SECRETAIRE, CodeRole.ADMIN):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                "Seuls les comptes du personnel passent de secrétaire à administrateur ou l'inverse.",
            )
        retire_un_admin = compte.role.code == CodeRole.ADMIN and (desactive or nouveau_role != CodeRole.ADMIN)
        if retire_un_admin and compte.id == administrateur.id:
            message = "Vous ne pouvez pas désactiver ni rétrograder votre propre compte."
            raise HTTPException(status.HTTP_409_CONFLICT, message)
        if retire_un_admin and compte.actif and self.repository.nombre_admins_actifs() <= 1:
            raise HTTPException(status.HTTP_409_CONFLICT, "La clinique doit garder au moins un administrateur actif.")

        if nouveau_role != compte.role.code:
            compte.role = self.repository.role(nouveau_role)
        if demande.actif is not None:
            compte.actif = demande.actif
        self.session.commit()
        return CompteAdmin.depuis(compte)

    def nouveau_mot_de_passe(self, compte_id: int) -> MotDePasseProvisoire:
        """Remplace le mot de passe d'un compte (oubli signalé au secrétariat, compte créé sans mot de passe)."""
        compte = self._compte(compte_id)
        mot_de_passe = mot_de_passe_provisoire()
        compte.mot_de_passe_hash = hacher_mot_de_passe(mot_de_passe)
        self.session.commit()
        return MotDePasseProvisoire(mot_de_passe_provisoire=mot_de_passe)

    def _compte(self, compte_id: int) -> Utilisateur:
        compte = self.repository.par_id(compte_id)
        if compte is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Compte introuvable.")
        return compte
