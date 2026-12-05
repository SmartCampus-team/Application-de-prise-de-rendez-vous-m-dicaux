"""Environnement Alembic : relie les migrations aux modèles et à la base de l'API."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

import app.models  # noqa: F401  (enregistre toutes les tables dans Base.metadata)
from app.core.config import settings
from app.core.database import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Même base que l'API ; « % » doublé car le fichier .ini l'interprète.
config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))

target_metadata = Base.metadata


def options_communes(url: str) -> dict:
    return {
        "target_metadata": target_metadata,
        "compare_type": True,
        # SQLite ne sait pas modifier une colonne ou une contrainte : Alembic recrée la table.
        "render_as_batch": url.startswith("sqlite"),
    }


def run_migrations_offline() -> None:
    """Génère le SQL sans se connecter : alembic upgrade head --sql"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, literal_binds=True, dialect_opts={"paramstyle": "named"}, **options_communes(url))
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    # Les tests peuvent fournir leur propre connexion (base temporaire).
    connexion_fournie = config.attributes.get("connection")
    if connexion_fournie is not None:
        context.configure(connection=connexion_fournie, **options_communes(str(connexion_fournie.engine.url)))
        with context.begin_transaction():
            context.run_migrations()
        return

    moteur = engine_from_config(config.get_section(config.config_ini_section, {}), prefix="sqlalchemy.", poolclass=pool.NullPool)
    with moteur.connect() as connexion:
        context.configure(connection=connexion, **options_communes(settings.database_url))
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
