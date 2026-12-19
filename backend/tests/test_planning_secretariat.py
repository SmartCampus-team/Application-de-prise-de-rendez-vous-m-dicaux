"""US21 · Planning du secrétariat (BF15) : la journée de tous les médecins actifs, une colonne chacun."""

from datetime import datetime, time

import pytest

from app.models import CodeRole, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_specialite, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 16, 10, 0)  # mercredi 10:00
MATIN = [(jour, time(9), time(11)) for jour in range(5)]  # du lundi au vendredi, 9:00-11:00


@pytest.fixture
def clinique(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    cardiologie = creer_specialite(session, "Cardiologie", "cardiologie")
    pediatrie = creer_specialite(session, "Pédiatrie", "pediatrie")
    return {
        "tazi": creer_medecin(session, "Nadia", "Tazi", [pediatrie], MATIN, duree=60),
        "benali": creer_medecin(session, "Salma", "Benali", [cardiologie], MATIN, duree=30),
        "ancien": creer_medecin(session, "Ali", "Ancien", [cardiologie], MATIN, actif=False),
        "sara": creer_utilisateur(session, prenom="Sara", nom="Bennani"),
        "secretaire": entetes(creer_utilisateur(session, CodeRole.SECRETAIRE)),
    }


def planning(client, clinique, **parametres):
    reponse = client.get("/secretariat/planning", params=parametres, headers=clinique["secretaire"])
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_une_colonne_par_medecin_actif_triee_par_nom(client, clinique):
    corps = planning(client, clinique)
    assert (corps["date"], corps["aujourdhui"]) == ("2026-12-16", "2026-12-16")  # par défaut, aujourd'hui
    assert [c["medecin"] for c in corps["medecins"]] == ["Dr Salma Benali", "Dr Nadia Tazi"]  # Dr Ancien désactivé
    benali, tazi = corps["medecins"]
    assert (benali["specialites"], benali["duree_creneau_minutes"]) == (["Cardiologie"], 30)
    assert [e["debut"][11:16] for e in benali["entrees"]] == ["09:00", "09:30", "10:00", "10:30"]
    assert [e["debut"][11:16] for e in tazi["entrees"]] == ["09:00", "10:00"]  # RG04 : durée propre au médecin


def test_rendez_vous_avec_motif_et_compteurs_du_jour(client, session, clinique):
    sara, benali = clinique["sara"], clinique["benali"]
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 16, 10, 30), motif="Palpitations")
    creer_rendez_vous(session, sara, benali, datetime(2026, 12, 16, 9, 0), StatutRendezVous.ANNULE)
    creer_rendez_vous(session, sara, clinique["tazi"], datetime(2026, 12, 17, 9, 0))  # demain : pas compté

    corps = planning(client, clinique, date="2026-12-16")

    entrees = corps["medecins"][0]["entrees"]
    rendez_vous = next(e for e in entrees if e["type"] == "rendez_vous")
    assert rendez_vous["rendez_vous"]["patient"] == "Sara Bennani"
    assert rendez_vous["rendez_vous"]["motif"] == "Palpitations"  # le secrétariat voit les motifs (BNF05)
    assert entrees[0] == {**entrees[0], "type": "libre", "passe": True}  # 09:00 libéré par l'annulation, passé
    # créneaux libres encore à venir : 10:00 chez chacun des deux médecins (09:00 et 09:30 sont passés)
    assert corps["compteurs"] == {"rendez_vous": 1, "creneaux_libres": 2, "annulations": 1}


def test_filtres_specialite_et_medecin(client, clinique):
    cardiologie = planning(client, clinique, specialite="cardiologie")
    assert [c["medecin"] for c in cardiologie["medecins"]] == ["Dr Salma Benali"]
    un_seul = planning(client, clinique, medecin=clinique["tazi"].id)
    assert [c["medecin"] for c in un_seul["medecins"]] == ["Dr Nadia Tazi"]
    aucun = planning(client, clinique, specialite="dermatologie")
    assert aucun["medecins"] == [] and aucun["compteurs"] == {"rendez_vous": 0, "creneaux_libres": 0, "annulations": 0}


def test_jour_sans_consultation(client, clinique):
    samedi = planning(client, clinique, date="2026-12-19")
    assert all(not c["consultation"] and c["entrees"] == [] for c in samedi["medecins"])


def test_rg11_les_rendez_vous_passes_sont_clos(client, session, clinique):
    creer_rendez_vous(session, clinique["sara"], clinique["benali"], datetime(2026, 12, 15, 9, 0))
    hier = planning(client, clinique, date="2026-12-15")["medecins"][0]["entrees"]
    assert next(e for e in hier if e["type"] == "rendez_vous")["rendez_vous"]["statut"] == "termine"


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.MEDECIN, CodeRole.ADMIN])
def test_reserve_au_secretariat(client, session, clinique, role):
    assert client.get("/secretariat/planning", headers=entetes(creer_utilisateur(session, role))).status_code == 403
