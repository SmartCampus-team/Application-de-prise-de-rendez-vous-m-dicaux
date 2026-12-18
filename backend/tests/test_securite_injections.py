"""T10 · Injections SQL (BNF03) : aucune requête construite par concaténation, et les attaques classiques échouent.

1. Analyse du code : dans app/ et scripts/, `text()`, `execute()` et `exec_driver_sql()` ne reçoivent jamais une
   chaîne assemblée (f-string, +, %, .format()). Toute requête passe par l'ORM SQLAlchemy, qui envoie les
   valeurs en paramètres séparés de la requête.
2. Essais d'injection sur les routes qui reçoivent du texte : connexion et recherche de médecins.
"""

import ast
from pathlib import Path

import pytest

from tests.utilitaires import creer_medecin, creer_specialite, creer_utilisateur

DOSSIER_BACKEND = Path(__file__).resolve().parents[1]
FONCTIONS_SQL = {"text", "execute", "exec_driver_sql", "executescript"}


def _nom_appele(appel: ast.Call) -> str | None:
    if isinstance(appel.func, ast.Name):
        return appel.func.id
    if isinstance(appel.func, ast.Attribute):
        return appel.func.attr
    return None


def _chaine_assemblee(noeud: ast.AST) -> bool:
    """f-string, concaténation, formatage % ou .format() : la requête dépendrait d'une valeur."""
    if isinstance(noeud, ast.JoinedStr):
        return True
    if isinstance(noeud, ast.BinOp) and isinstance(noeud.op, (ast.Add, ast.Mod)):
        return True
    return isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Attribute) and noeud.func.attr == "format"


def requetes_assemblees() -> list[str]:
    trouvees = []
    for fichier in sorted([*DOSSIER_BACKEND.glob("app/**/*.py"), *DOSSIER_BACKEND.glob("scripts/**/*.py")]):
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        for noeud in ast.walk(arbre):
            if isinstance(noeud, ast.Call) and _nom_appele(noeud) in FONCTIONS_SQL and noeud.args:
                if _chaine_assemblee(noeud.args[0]):
                    trouvees.append(f"{fichier.relative_to(DOSSIER_BACKEND)}:{noeud.lineno}")
    return trouvees


def test_aucune_requete_sql_construite_par_concatenation():
    assert requetes_assemblees() == []


def test_l_analyse_detecte_bien_une_requete_assemblee():
    exemple = ast.parse('session.execute(text(f"SELECT * FROM utilisateur WHERE email = \'{email}\'"))')
    appels = [n for n in ast.walk(exemple) if isinstance(n, ast.Call) and _nom_appele(n) == "text"]
    assert _chaine_assemblee(appels[0].args[0])


@pytest.mark.parametrize(
    ("email", "mot_de_passe"),
    [
        ("' OR '1'='1", "' OR '1'='1"),
        ("patient@atlas-sante.test' --", "nimporte"),
        ("patient@atlas-sante.test", "' OR 1=1 --"),
    ],
)
def test_injection_dans_la_connexion_refusee(client, session, email, mot_de_passe):
    creer_utilisateur(session, email="patient@atlas-sante.test")
    reponse = client.post("/auth/login", json={"email": email, "mot_de_passe": mot_de_passe})
    assert reponse.status_code in (401, 422)
    assert "jeton" not in reponse.json()


@pytest.mark.parametrize(
    "parametres",
    [
        {"q": "' OR 1=1 --"},
        {"q": "%%"},
        {"q": "be' UNION SELECT email, mot_de_passe_hash FROM utilisateur --"},
        {"specialite": "cardiologie' OR '1'='1"},
    ],
)
def test_injection_dans_la_recherche_ne_renvoie_rien(client, session, parametres):
    cardiologie = creer_specialite(session, "Cardiologie")
    creer_medecin(session, "Salma", "Benali", specialites=[cardiologie])
    creer_medecin(session, "Omar", "Berrada", specialites=[cardiologie])
    reponse = client.get("/medecins", params=parametres)
    assert reponse.status_code in (200, 422)
    if reponse.status_code == 200:
        assert reponse.json() == []
    assert len(client.get("/medecins").json()) == 2  # la table est intacte
