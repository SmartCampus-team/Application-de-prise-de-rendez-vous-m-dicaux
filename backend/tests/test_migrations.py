"""La migration Alembic crée exactement le schéma décrit par les modèles."""

from pathlib import Path

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect

from app.core.database import Base

DOSSIER_BACKEND = Path(__file__).resolve().parents[1]
TABLES_ATTENDUES = {
    "role",
    "utilisateur",
    "patient",
    "medecin",
    "specialite",
    "medecin_specialite",
    "horaire",
    "indisponibilite",
    "rendez_vous",
    "journal_audit",
}


def configuration_alembic(connexion) -> Config:
    configuration = Config(str(DOSSIER_BACKEND / "alembic.ini"))
    configuration.attributes["connection"] = connexion
    return configuration


def test_upgrade_cree_les_tables_et_correspond_aux_modeles(tmp_path):
    moteur = create_engine(f"sqlite:///{tmp_path / 'migration.db'}")
    with moteur.begin() as connexion:
        command.upgrade(configuration_alembic(connexion), "head")

    with moteur.connect() as connexion:
        assert TABLES_ATTENDUES <= set(inspect(connexion).get_table_names())
        differences = compare_metadata(MigrationContext.configure(connexion), Base.metadata)
    assert differences == [], f"La migration ne correspond pas aux modèles : {differences}"

    contraintes = inspect(moteur).get_unique_constraints("rendez_vous")
    assert {"name": "uq_rendez_vous_creneau_actif", "column_names": ["medecin_id", "date_heure", "actif"]} in [
        {"name": c["name"], "column_names": c["column_names"]} for c in contraintes
    ]


def test_downgrade_supprime_toutes_les_tables(tmp_path):
    moteur = create_engine(f"sqlite:///{tmp_path / 'migration.db'}")
    with moteur.begin() as connexion:
        command.upgrade(configuration_alembic(connexion), "head")
        command.downgrade(configuration_alembic(connexion), "base")

    assert set(inspect(moteur).get_table_names()) <= {"alembic_version"}
