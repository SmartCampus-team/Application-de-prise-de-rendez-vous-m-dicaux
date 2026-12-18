"""US18 · Agenda du médecin (BF14) et confidentialité du motif (BNF05).

Le motif d'un rendez-vous n'est visible que par le médecin concerné et le secrétariat : l'agenda est celui
du médecin connecté, sans identifiant dans l'adresse ; un autre médecin ne voit jamais ces rendez-vous.
"""

from datetime import date, datetime, time

import pytest

from app.models import CodeRole, Indisponibilite, MotifIndisponibilite, StatutRendezVous
from tests.utilitaires import creer_medecin, creer_rendez_vous, creer_utilisateur, entetes

MAINTENANT = datetime(2026, 12, 15, 10, 0)  # mardi 10:00
MATINS = [(jour, time(9), time(11)) for jour in range(5)]  # du lundi au vendredi, 4 créneaux de 30 minutes


@pytest.fixture
def cabinet(session, figer_maintenant):
    figer_maintenant(MAINTENANT)
    benali = creer_medecin(session, "Salma", "Benali", horaires=MATINS, duree=30)
    tazi = creer_medecin(session, "Nadia", "Tazi", horaires=MATINS, duree=30)
    sara = creer_utilisateur(session, prenom="Sara", nom="Bennani")
    return {"benali": benali, "tazi": tazi, "sara": sara}


def agenda(client, medecin, **parametres):
    reponse = client.get("/medecins/moi/agenda", params=parametres, headers=entetes(medecin.utilisateur))
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_semaine_par_defaut_du_lundi_au_dimanche(client, cabinet):
    corps = agenda(client, cabinet["benali"])
    assert (corps["debut"], corps["fin"], corps["aujourdhui"]) == ("2026-12-14", "2026-12-20", "2026-12-15")
    assert [j["date"] for j in corps["jours"]][:2] == ["2026-12-14", "2026-12-15"]
    assert [j["consultation"] for j in corps["jours"]] == [True] * 5 + [False] * 2
    assert corps["medecin"] == "Dr Salma Benali"


def test_un_jour_montre_les_rendez_vous_et_les_creneaux_libres(client, session, cabinet):
    creer_rendez_vous(session, cabinet["sara"], cabinet["benali"], datetime(2026, 12, 16, 9, 30), motif="Palpitations")
    mercredi = agenda(client, cabinet["benali"], debut="2026-12-16", fin="2026-12-16")["jours"][0]
    resume = [(e["type"], e["debut"][11:16]) for e in mercredi["entrees"]]
    assert resume == [("libre", "09:00"), ("rendez_vous", "09:30"), ("libre", "10:00"), ("libre", "10:30")]
    rendez_vous = mercredi["entrees"][1]["rendez_vous"]
    assert (rendez_vous["patient"], rendez_vous["motif"], rendez_vous["statut_libelle"]) == (
        "Sara Bennani",
        "Palpitations",
        "À venir",
    )


def test_bnf05_un_autre_medecin_ne_voit_ni_le_rendez_vous_ni_son_motif(client, session, cabinet):
    creer_rendez_vous(session, cabinet["sara"], cabinet["benali"], datetime(2026, 12, 16, 9, 30), motif="Palpitations")
    semaine_de_tazi = agenda(client, cabinet["tazi"])
    assert "Palpitations" not in str(semaine_de_tazi)
    assert "Sara Bennani" not in str(semaine_de_tazi)
    assert all(e["type"] != "rendez_vous" for j in semaine_de_tazi["jours"] for e in j["entrees"])


@pytest.mark.parametrize("role", [CodeRole.PATIENT, CodeRole.SECRETAIRE, CodeRole.ADMIN])
def test_bnf05_l_agenda_est_reserve_aux_medecins(client, session, cabinet, role):
    compte = creer_utilisateur(session, role)
    assert client.get("/medecins/moi/agenda", headers=entetes(compte)).status_code == 403


def test_les_motifs_ne_sortent_jamais_par_les_pages_publiques(client, session, cabinet):
    creer_rendez_vous(session, cabinet["sara"], cabinet["benali"], datetime(2026, 12, 16, 9, 30), motif="Palpitations")
    medecin_id = cabinet["benali"].id
    for adresse in (f"/medecins/{medecin_id}", f"/medecins/{medecin_id}/creneaux?date=2026-12-16", "/medecins"):
        assert "Palpitations" not in client.get(adresse).text


def test_les_periodes_bloquees_sont_grisees(client, session, cabinet):
    session.add(
        Indisponibilite(
            medecin_id=cabinet["benali"].id,
            debut=datetime(2026, 12, 17, 10, 0),
            fin=datetime(2026, 12, 17, 12, 0),
            motif=MotifIndisponibilite.FORMATION,
        )
    )
    session.commit()
    jeudi = agenda(client, cabinet["benali"], debut="2026-12-17", fin="2026-12-17")["jours"][0]
    assert [(e["type"], e["debut"][11:16]) for e in jeudi["entrees"]] == [
        ("libre", "09:00"),
        ("libre", "09:30"),
        ("bloque", "10:00"),
        ("bloque", "10:30"),
    ]
    assert jeudi["entrees"][2]["periode"]["motif_libelle"] == "Formation"


def test_annules_absents_et_passes(client, session, cabinet):
    sara = cabinet["sara"]
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 14, 9, 0))  # lundi, fini : Terminé (RG11)
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 14, 9, 30), StatutRendezVous.ABSENT)
    creer_rendez_vous(session, sara, cabinet["benali"], datetime(2026, 12, 17, 9, 0), StatutRendezVous.ANNULE)
    lundi, _, _, jeudi = agenda(client, cabinet["benali"], debut="2026-12-14", fin="2026-12-17")["jours"]
    assert [e["rendez_vous"]["statut_libelle"] for e in lundi["entrees"] if e["rendez_vous"]] == ["Terminé", "Absent"]
    assert all(e["passe"] for e in lundi["entrees"])
    assert jeudi["entrees"][0]["type"] == "libre"  # un rendez-vous annulé libère son créneau (RG09)


def test_periode_trop_longue_ou_inversee(client, cabinet):
    def lire(debut, fin):
        parametres = {"debut": debut, "fin": fin}
        return client.get("/medecins/moi/agenda", params=parametres, headers=entetes(cabinet["benali"].utilisateur))

    assert lire("2026-12-01", "2027-01-15").status_code == 422  # plus de 31 jours
    assert lire("2026-12-20", "2026-12-14").status_code == 422  # fin avant début


def test_le_jour_choisi_peut_etre_hors_de_la_semaine_courante(client, cabinet):
    corps = agenda(client, cabinet["benali"], debut=date(2027, 1, 4).isoformat())
    assert (corps["debut"], corps["fin"]) == ("2027-01-04", "2027-01-10")
