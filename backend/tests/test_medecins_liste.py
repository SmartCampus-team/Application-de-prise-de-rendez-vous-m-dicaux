"""GET /medecins et GET /specialites (US05, BF04)."""

from datetime import time

from tests.utilitaires import creer_medecin, creer_specialite

MATIN = (time(9), time(12))


def test_liste_des_medecins_actifs_avec_leurs_specialites(client, session):
    cardiologie = creer_specialite(session, "Cardiologie")
    creer_medecin(
        session, "Salma", "Benali", specialites=[cardiologie], horaires=[(0, *MATIN)], presentation="Cardiologue."
    )

    reponse = client.get("/medecins")

    assert reponse.status_code == 200
    assert reponse.json() == [
        {
            "id": reponse.json()[0]["id"],
            "prenom": "Salma",
            "nom": "Benali",
            "nom_affiche": "Dr Salma Benali",
            "initiales": "SB",
            "presentation": "Cardiologue.",
            "photo_url": None,
            "specialites": [{"id": cardiologie.id, "nom": "Cardiologie", "slug": "cardiologie"}],
            "reservable": True,
        }
    ]


def test_un_medecin_desactive_n_apparait_pas(client, session):
    creer_medecin(session, "Omar", "Berrada", actif=False)
    creer_medecin(session, "Karim", "Alaoui")

    noms = [m["nom"] for m in client.get("/medecins").json()]

    assert noms == ["Alaoui"]


def test_les_medecins_sont_tries_par_nom(client, session):
    for prenom, nom in (("Nadia", "Tazi"), ("Karim", "Alaoui"), ("Salma", "Benali")):
        creer_medecin(session, prenom, nom)

    assert [m["nom"] for m in client.get("/medecins").json()] == ["Alaoui", "Benali", "Tazi"]


def test_un_medecin_sans_horaires_n_est_pas_reservable(client, session):
    creer_medecin(session, horaires=[])

    assert client.get("/medecins").json()[0]["reservable"] is False


def test_une_specialite_desactivee_est_masquee(client, session):
    active = creer_specialite(session, "Pédiatrie", "pediatrie")
    inactive = creer_specialite(session, "Ancienne", "ancienne", active=False)
    creer_medecin(session, specialites=[active, inactive])

    assert [s["slug"] for s in client.get("/medecins").json()[0]["specialites"]] == ["pediatrie"]
    assert [s["slug"] for s in client.get("/specialites").json()] == ["pediatrie"]


def test_la_liste_est_publique(client):
    assert client.get("/medecins").status_code == 200
    assert client.get("/specialites").status_code == 200
