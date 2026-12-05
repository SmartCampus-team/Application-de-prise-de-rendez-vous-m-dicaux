"""Connexion à la base de données avec SQLAlchemy 2."""

import sqlite3
from collections.abc import Iterator

from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# Noms de contraintes stables : Alembic peut ainsi les retrouver et les modifier,
# y compris sur SQLite, et ils sont identiques en local (SQLite) et en démo (MySQL).
CONVENTION_DE_NOMMAGE = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Classe mère de tous les modèles de app/models."""

    metadata = MetaData(naming_convention=CONVENTION_DE_NOMMAGE)


def creer_moteur(url: str) -> Engine:
    options = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=options, pool_pre_ping=True)


engine = creer_moteur(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@event.listens_for(Engine, "connect")
def activer_cles_etrangeres_sqlite(connexion_dbapi, _enregistrement) -> None:
    """SQLite n'applique les clés étrangères que si on le lui demande à chaque connexion."""
    if isinstance(connexion_dbapi, sqlite3.Connection):
        curseur = connexion_dbapi.cursor()
        curseur.execute("PRAGMA foreign_keys=ON")
        curseur.close()


def get_db() -> Iterator[Session]:
    """Dépendance FastAPI : une session par requête, toujours refermée."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
