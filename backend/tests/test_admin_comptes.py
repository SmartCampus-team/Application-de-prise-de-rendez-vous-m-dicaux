"""/admin/comptes (US27, BF23, RG02) : comptes du personnel, rôles et désactivation."""

import pytest

from app.models import CodeRole
from tests.utilitaires import MOT_DE_PASSE, creer_utilisateur, entetes


@pytest.fixture
def admin(session):
    return creer_utilisateur(session, CodeRole.ADMIN, prenom="Admin", nom="Atlas")


def connexion(client, email, mot_de_passe):
    return client.post("/auth/login", json={"email": email, "mot_de_passe": mot_de_passe})


def test_liste_par_role_puis_par_nom_avec_filtres(client, session, admin):
    creer_utilisateur(session, CodeRole.PATIENT, prenom="Sara", nom="Bennani")
    creer_utilisateur(session, CodeRole.SECRETAIRE, prenom="Khadija", nom="Naciri")
    creer_utilisateur(session, CodeRole.MEDECIN, prenom="Salma", nom="Bénali")

    tous = client.get("/admin/comptes", headers=entetes(admin)).json()
    assert [(c["role"], c["nom"]) for c in tous] == [
        ("admin", "Atlas"),
        ("secretaire", "Naciri"),
        ("medecin", "Bénali"),
        ("patient", "Bennani"),
    ]
    assert tous[1]["role_libelle"] == "Secrétaire"
    assert "mot_de_passe_hash" not in str(tous)

    secretaires = client.get("/admin/comptes", params={"role": "secretaire"}, headers=entetes(admin)).json()
    assert [c["nom"] for c in secretaires] == ["Naciri"]
    recherche = client.get("/admin/comptes", params={"q": "BENALI"}, headers=entetes(admin)).json()
    assert [c["nom"] for c in recherche] == ["Bénali"]  # sans tenir compte des accents ni des majuscules


def test_creer_un_compte_secretaire_avec_un_mot_de_passe_provisoire(client, admin):
    demande = {"prenom": "Meryem", "nom": "Alami", "email": "meryem.alami@atlas-sante.test", "role": "secretaire"}

    reponse = client.post("/admin/comptes", json=demande, headers=entetes(admin))

    assert reponse.status_code == 201
    corps = reponse.json()
    assert (corps["role"], corps["actif"]) == ("secretaire", True)
    assert len(corps["mot_de_passe_provisoire"]) == 12
    connecte = connexion(client, "meryem.alami@atlas-sante.test", corps["mot_de_passe_provisoire"])
    assert connecte.status_code == 200
    assert connecte.json()["utilisateur"]["role"] == "secretaire"


@pytest.mark.parametrize("role", ["patient", "medecin", "inconnu"])
def test_on_ne_cree_ici_ni_patient_ni_medecin(client, admin, role):
    demande = {"prenom": "Test", "nom": "Compte", "email": "test.compte@atlas-sante.test", "role": role}
    assert client.post("/admin/comptes", json=demande, headers=entetes(admin)).status_code == 422


def test_adresse_deja_utilisee(client, session, admin):
    creer_utilisateur(session, CodeRole.PATIENT, email="deja@atlas-sante.test")
    demande = {"prenom": "Test", "nom": "Compte", "email": "DEJA@atlas-sante.test", "role": "admin"}
    reponse = client.post("/admin/comptes", json=demande, headers=entetes(admin))
    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Un compte existe déjà avec cette adresse e-mail."


def test_promouvoir_puis_retrograder_une_secretaire(client, session, admin):
    khadija = creer_utilisateur(session, CodeRole.SECRETAIRE)

    promue = client.patch(f"/admin/comptes/{khadija.id}", json={"role": "admin"}, headers=entetes(admin))
    assert (promue.status_code, promue.json()["role"]) == (200, "admin")
    assert client.get("/admin/comptes", headers=entetes(khadija)).status_code == 200  # le rôle est relu en base

    retrogradee = client.patch(f"/admin/comptes/{khadija.id}", json={"role": "secretaire"}, headers=entetes(admin))
    assert retrogradee.json()["role"] == "secretaire"
    assert client.get("/admin/comptes", headers=entetes(khadija)).status_code == 403


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN])
def test_un_patient_ou_un_medecin_garde_son_role(client, session, admin, role):
    compte = creer_utilisateur(session, role)
    reponse = client.patch(f"/admin/comptes/{compte.id}", json={"role": "admin"}, headers=entetes(admin))
    assert reponse.status_code == 422


def test_desactiver_empeche_la_connexion_puis_reactiver(client, session, admin):
    sara = creer_utilisateur(session, CodeRole.PATIENT, email="sara@atlas-sante.test")
    jeton = entetes(sara)

    reponse = client.patch(f"/admin/comptes/{sara.id}", json={"actif": False}, headers=entetes(admin))

    assert reponse.json()["actif"] is False
    assert connexion(client, "sara@atlas-sante.test", MOT_DE_PASSE).status_code == 403  # « compte désactivé »
    assert client.get("/auth/moi", headers=jeton).status_code == 401  # même avec une session déjà ouverte
    client.patch(f"/admin/comptes/{sara.id}", json={"actif": True}, headers=entetes(admin))
    assert connexion(client, "sara@atlas-sante.test", MOT_DE_PASSE).status_code == 200


def test_ni_se_desactiver_ni_se_retrograder_soi_meme(client, session, admin):
    creer_utilisateur(session, CodeRole.ADMIN)  # un autre administrateur existe : seule la règle « soi-même » joue
    for demande in ({"actif": False}, {"role": "secretaire"}):
        reponse = client.patch(f"/admin/comptes/{admin.id}", json=demande, headers=entetes(admin))
        assert reponse.status_code == 409
        assert reponse.json()["detail"] == "Vous ne pouvez pas désactiver ni rétrograder votre propre compte."


def test_la_clinique_garde_un_administrateur_actif(client, session, admin):
    second = creer_utilisateur(session, CodeRole.ADMIN)
    assert client.patch(f"/admin/comptes/{admin.id}", json={"actif": False}, headers=entetes(second)).status_code == 200

    # second est maintenant le seul administrateur actif ; un administrateur désactivé ne compte pas
    for demande in ({"actif": False}, {"role": "secretaire"}):
        reponse = client.patch(f"/admin/comptes/{second.id}", json=demande, headers=entetes(second))
        assert reponse.status_code == 409


def test_nouveau_mot_de_passe_provisoire(client, session, admin):
    sara = creer_utilisateur(session, CodeRole.PATIENT, email="sara@atlas-sante.test")

    reponse = client.post(f"/admin/comptes/{sara.id}/mot-de-passe-provisoire", headers=entetes(admin))

    nouveau = reponse.json()["mot_de_passe_provisoire"]
    assert connexion(client, "sara@atlas-sante.test", MOT_DE_PASSE).status_code == 401  # l'ancien ne marche plus
    assert connexion(client, "sara@atlas-sante.test", nouveau).status_code == 200


def test_compte_introuvable(client, admin):
    assert client.patch("/admin/comptes/999", json={"actif": False}, headers=entetes(admin)).status_code == 404
    assert client.post("/admin/comptes/999/mot-de-passe-provisoire", headers=entetes(admin)).status_code == 404
