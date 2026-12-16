from sqlalchemy import select

from app.core.security import verifier_mot_de_passe
from app.models import CodeRole, Medecin, Patient, Role, Specialite, Utilisateur
from scripts.donnees_fictives import MOT_DE_PASSE_DE_TEST, base_contient_des_donnees, charger_donnees, vider_tables


def test_jeu_de_donnees_complet(session):
    charger_donnees(session)
    session.commit()

    assert session.query(Specialite).count() == 6
    assert session.query(Medecin).count() == 8
    assert session.query(Patient).count() >= 3
    roles_utilises = set(session.scalars(select(Role.code).join(Utilisateur)))
    assert roles_utilises == set(CodeRole)  # au moins un compte par rôle


def test_chaque_medecin_a_une_specialite_et_des_horaires(session):
    charger_donnees(session)
    session.commit()

    for medecin in session.scalars(select(Medecin)):
        assert medecin.specialites, medecin.utilisateur.nom_complet
        assert medecin.horaires, medecin.utilisateur.nom_complet


def test_mots_de_passe_haches(session):
    charger_donnees(session)
    session.commit()

    compte = session.scalar(select(Utilisateur).where(Utilisateur.email == "patient@atlas-sante.test"))
    assert compte.mot_de_passe_hash != MOT_DE_PASSE_DE_TEST
    assert verifier_mot_de_passe(MOT_DE_PASSE_DE_TEST, compte.mot_de_passe_hash)


def test_reinitialiser_puis_recharger(session):
    charger_donnees(session)
    session.commit()

    vider_tables(session)
    session.commit()
    assert not base_contient_des_donnees(session)

    charger_donnees(session)
    session.commit()
    assert session.query(Medecin).count() == 8


def test_rendez_vous_de_sara_pour_la_recette_de_l_historique(session):
    """US14 : un rendez-vous par statut dans le passé, un passé encore « À venir » (RG11), un dans moins de 3 h."""
    from datetime import timedelta

    from app.models import JournalAudit, RendezVous, StatutRendezVous
    from app.services.creneaux_service import maintenant_clinique
    from app.services.regles import modifiable_en_ligne

    charger_donnees(session)
    session.commit()

    sara = session.scalar(select(Utilisateur).where(Utilisateur.email == "patient@atlas-sante.test"))
    rendez_vous = sorted(session.scalars(select(RendezVous)), key=lambda r: r.date_heure)
    assert {r.patient_id for r in rendez_vous} == {sara.patient.id}
    assert [r.statut for r in rendez_vous] == [
        StatutRendezVous.TERMINE,
        StatutRendezVous.ABSENT,
        StatutRendezVous.ANNULE,
        StatutRendezVous.A_VENIR,
        StatutRendezVous.A_VENIR,
    ]
    maintenant = maintenant_clinique()
    proche = rendez_vous[-1]
    assert timedelta(hours=1, minutes=59) <= proche.date_heure - maintenant <= timedelta(hours=2, minutes=15)
    assert not modifiable_en_ligne(proche, maintenant)  # RG08
    assert session.query(JournalAudit).count() == 6  # 5 créations et 1 annulation
