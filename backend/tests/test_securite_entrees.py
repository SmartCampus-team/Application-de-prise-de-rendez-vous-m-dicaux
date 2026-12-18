"""T10 · XSS (BNF03) : les entrées sont validées par Pydantic, et un texte saisi revient toujours comme du texte.

- Un nom ou un prénom ne contient que des lettres, espaces, apostrophes et tirets : `<script>` est refusé (422).
- Un texte libre (présentation d'un médecin, motif d'un rendez-vous) est rendu tel quel, en JSON : le site
  React l'affiche comme du texte et n'interprète jamais de HTML (règle react/no-danger du lint).
"""

import pytest

from app.models import CodeRole
from tests.utilitaires import creer_medecin, creer_specialite, creer_utilisateur, entetes

ATTAQUES = ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "Sara\" onmouseover=\"alert(1)", "Robert'); --"]


def formulaire(**valeurs):
    return {
        "prenom": "Sara",
        "nom": "Bennani",
        "email": "sara@atlas-sante.test",
        "telephone": "0612345678",
        "mot_de_passe": "MotDePasse123!",
        "confirmation_mot_de_passe": "MotDePasse123!",
        "consentement": True,
    } | valeurs


@pytest.mark.parametrize("attaque", ATTAQUES)
def test_inscription_refuse_du_code_dans_le_nom(client, attaque):
    reponse = client.post("/auth/register", json=formulaire(prenom=attaque))
    assert reponse.status_code == 422
    erreur = reponse.json()["detail"][0]
    assert erreur["loc"][-1] == "prenom"
    assert "Lettres, espaces, apostrophes et tirets" in erreur["msg"]


@pytest.mark.parametrize("nom", ["El Amrani", "Aït-Ouarrime", "O'Neil", "Benjelloun", "بناني"])
def test_inscription_accepte_les_vrais_noms(client, nom):
    reponse = client.post("/auth/register", json=formulaire(nom=nom))
    assert reponse.status_code == 201, reponse.text


def test_l_administration_refuse_du_code_dans_le_nom_d_un_medecin(client, session):
    admin = creer_utilisateur(session, CodeRole.ADMIN)
    cardiologie = creer_specialite(session, "Cardiologie")
    reponse = client.post(
        "/admin/medecins",
        headers=entetes(admin),
        json={
            "prenom": "Rachid",
            "nom": "<img src=x onerror=alert(1)>",
            "email": "rachid.fassi@atlas-sante.test",
            "specialite_ids": [cardiologie.id],
            "duree_creneau_minutes": 30,
        },
    )
    assert reponse.status_code == 422
    assert reponse.json()["detail"][0]["loc"][-1] == "nom"


def test_un_texte_libre_revient_comme_du_texte_en_json(client, session):
    medecin = creer_medecin(session, presentation="<b>Cardiologue</b> <script>alert(1)</script>")
    reponse = client.get(f"/medecins/{medecin.id}")
    assert reponse.headers["content-type"].startswith("application/json")
    assert reponse.json()["presentation"] == "<b>Cardiologue</b> <script>alert(1)</script>"


def test_slug_de_specialite_mal_forme_refuse(client):
    assert client.get("/medecins", params={"specialite": "<script>"}).status_code == 422
